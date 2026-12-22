
import cv2
import numpy as np
import hashlib
import struct


# ==========================================
# TRACE INVISIBLE WATERMARK
# DCT-based watermark prototype
# ==========================================

BLOCK_SIZE = 8
REPEAT_BITS = 3

# Two mid-frequency DCT coefficients
COEFF_A = (2, 3)
COEFF_B = (3, 2)

MAGIC = b"TRC1"


def _bytes_to_bits(data):
    return np.unpackbits(
        np.frombuffer(data, dtype=np.uint8)
    )


def _bits_to_bytes(bits):
    bits = np.asarray(bits, dtype=np.uint8)

    return np.packbits(bits).tobytes()


def _make_payload(record_id):
    """
    Build a fixed-length payload.
    The checksum detects accidental decoding errors.
    """

    record = record_id.encode("utf-8")

    if len(record) > 64:
        raise ValueError("Record ID is too long")

    record = record.ljust(64, b"\0")

    body = MAGIC + record

    checksum = hashlib.sha256(body).digest()[:4]

    return body + checksum


def _decode_payload(payload):
    if len(payload) != 72:
        return None

    body = payload[:-4]
    checksum = payload[-4:]

    expected = hashlib.sha256(body).digest()[:4]

    if checksum != expected:
        return None

    if body[:4] != MAGIC:
        return None

    record_id = body[4:68].rstrip(b"\0")

    try:
        return record_id.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _embed_bit(block, bit, strength):
    """
    Encode a bit by changing the relationship
    between two DCT coefficients.
    """

    dct = cv2.dct(
        np.float32(block)
    )

    a = COEFF_A
    b = COEFF_B

    value_a = dct[a]
    value_b = dct[b]

    midpoint = (value_a + value_b) / 2

    margin = strength / 2

    if bit == 1:
        dct[a] = midpoint + margin
        dct[b] = midpoint - margin
    else:
        dct[a] = midpoint - margin
        dct[b] = midpoint + margin

    return cv2.idct(dct)


def _extract_bit(block):
    dct = cv2.dct(
        np.float32(block)
    )

    return int(
        dct[COEFF_A] > dct[COEFF_B]
    )


def embed_watermark(
    input_path,
    output_path,
    record_id,
    strength=24
):
    """
    Embed an invisible record identifier into
    an image and save the watermarked image.
    """

    image = cv2.imread(
        str(input_path),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Could not read input image")

    height, width = image.shape[:2]

    usable_height = (height // BLOCK_SIZE) * BLOCK_SIZE
    usable_width = (width // BLOCK_SIZE) * BLOCK_SIZE

    if usable_height < 512 or usable_width < 512:
        raise ValueError(
            "Image must be at least 512 x 512 pixels"
        )

    payload = _make_payload(record_id)

    bits = _bytes_to_bits(payload)

    repeated_bits = np.repeat(
        bits,
        REPEAT_BITS
    )

    # Use luminance channel
    ycrcb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2YCrCb
    )

    y_channel = ycrcb[:, :, 0].astype(
        np.float32
    )

    blocks_per_row = usable_width // BLOCK_SIZE
    blocks_per_col = usable_height // BLOCK_SIZE

    total_blocks = blocks_per_row * blocks_per_col

    if len(repeated_bits) > total_blocks:
        raise ValueError(
            "Image does not have enough blocks"
        )

    # Spread bits across the image.
    # This improves resilience to small local crops,
    # but cannot guarantee crop survival.
    positions = np.linspace(
        0,
        total_blocks - 1,
        len(repeated_bits),
        dtype=int
    )

    for bit, position in zip(
        repeated_bits,
        positions
    ):

        row = (position // blocks_per_row) * BLOCK_SIZE
        col = (position % blocks_per_row) * BLOCK_SIZE

        block = y_channel[
            row:row + BLOCK_SIZE,
            col:col + BLOCK_SIZE
        ]

        y_channel[
            row:row + BLOCK_SIZE,
            col:col + BLOCK_SIZE
        ] = _embed_bit(
            block,
            int(bit),
            strength
        )

    ycrcb[:, :, 0] = np.clip(
        y_channel,
        0,
        255
    ).astype(np.uint8)

    output = cv2.cvtColor(
        ycrcb,
        cv2.COLOR_YCrCb2BGR
    )

    success = cv2.imwrite(
        str(output_path),
        output
    )

    if not success:
        raise ValueError("Could not save watermarked image")

    return {
        "status": "success",
        "record_id": record_id,
        "watermark_bits": len(bits),
        "repetition": REPEAT_BITS,
        "output_path": str(output_path)
    }


def extract_watermark(image_path):
    """
    Attempt to recover the record identifier
    from an image containing this watermark.
    """

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Could not read image")

    height, width = image.shape[:2]

    usable_height = (height // BLOCK_SIZE) * BLOCK_SIZE
    usable_width = (width // BLOCK_SIZE) * BLOCK_SIZE

    if usable_height < 512 or usable_width < 512:
        return {
            "found": False,
            "message": "Image is too small"
        }

    ycrcb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2YCrCb
    )

    y_channel = ycrcb[:, :, 0].astype(
        np.float32
    )

    blocks_per_row = usable_width // BLOCK_SIZE
    blocks_per_col = usable_height // BLOCK_SIZE

    total_blocks = blocks_per_row * blocks_per_col

    expected_bits = 72 * 8
    required_blocks = expected_bits * REPEAT_BITS

    positions = np.linspace(
        0,
        total_blocks - 1,
        required_blocks,
        dtype=int
    )

    extracted_bits = []

    for position in positions:

        row = (position // blocks_per_row) * BLOCK_SIZE
        col = (position % blocks_per_row) * BLOCK_SIZE

        block = y_channel[
            row:row + BLOCK_SIZE,
            col:col + BLOCK_SIZE
        ]

        extracted_bits.append(
            _extract_bit(block)
        )

    extracted_bits = np.asarray(
        extracted_bits,
        dtype=np.uint8
    ).reshape(-1, REPEAT_BITS)

    # Majority vote
    recovered_bits = (
        np.sum(extracted_bits, axis=1) >= 2
    ).astype(np.uint8)

    payload = _bits_to_bytes(
        recovered_bits
    )

    record_id = _decode_payload(payload)

    if record_id is None:
        return {
            "found": False,
            "message": "No valid watermark recovered"
        }

    return {
        "found": True,
        "record_id": record_id,
        "message": "Watermark recovered successfully"
    }
