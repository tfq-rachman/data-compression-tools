import json
import os
import zlib


def compress_zlib(input_path):
    with open(input_path, "rb") as f:
        raw_data = f.read()

    if not raw_data:
        raise ValueError("File kosong, tidak dapat dikompresi.")

    base_name, ext = os.path.splitext(input_path)
    compressed_data = zlib.compress(raw_data, level=9)

    header_data = {"ext": ext}
    header_bytes = json.dumps(header_data).encode("utf-8")
    header_len = len(header_bytes).to_bytes(4, byteorder="big")

    output_path = f"{base_name}_compressed.zcmp"
    with open(output_path, "wb") as f:
        f.write(header_len)
        f.write(header_bytes)
        f.write(compressed_data)

    return output_path


def decompress_zlib(input_path):
    with open(input_path, "rb") as f:
        header_len_bytes = f.read(4)
        if len(header_len_bytes) < 4:
            raise ValueError("Format file .zcmp tidak valid.")

        header_len = int.from_bytes(header_len_bytes, byteorder="big")
        header_bytes = f.read(header_len)
        header_data = json.loads(header_bytes.decode("utf-8"))
        compressed_data = f.read()

    decompressed_data = zlib.decompress(compressed_data)
    original_ext = header_data.get("ext", "")

    base_name, _ = os.path.splitext(input_path)
    clean_name = base_name.replace("_compressed", "")
    output_path = f"{clean_name}_decompressed{original_ext}"

    with open(output_path, "wb") as f:
        f.write(decompressed_data)

    return output_path