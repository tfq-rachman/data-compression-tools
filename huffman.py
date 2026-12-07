import heapq
import json
import os
from collections import Counter


class HuffmanNode:
    def __init__(self, char, freq, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right


def _build_huffman_tree(freq_dict):
    heap = []
    for idx, (char, freq) in enumerate(sorted(freq_dict.items())):
        node = HuffmanNode(char, freq)
        heapq.heappush(heap, (freq, idx, node))

    counter = len(heap)
    while len(heap) > 1:
        freq1, _, left = heapq.heappop(heap)
        freq2, _, right = heapq.heappop(heap)

        merged = HuffmanNode(None, freq1 + freq2, left, right)
        heapq.heappush(heap, (merged.freq, counter, merged))
        counter += 1

    return heap[0][2] if heap else None


def _generate_codes(node, current_code="", code_map=None):
    if code_map is None:
        code_map = {}

    if node is None:
        return code_map

    if node.char is not None:
        code_map[node.char] = current_code if current_code else "0"
        return code_map

    _generate_codes(node.left, current_code + "0", code_map)
    _generate_codes(node.right, current_code + "1", code_map)
    return code_map


def compress_huffman(input_path):
    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    if not text:
        raise ValueError("File teks kosong, tidak ada data untuk dikompresi.")

    freq_dict = dict(Counter(text))
    root = _build_huffman_tree(freq_dict)
    code_map = _generate_codes(root)

    encoded_bits = "".join(code_map[ch] for ch in text)

    padding = (8 - len(encoded_bits) % 8) % 8
    encoded_bits += "0" * padding

    compressed_bytes = bytearray()
    for i in range(0, len(encoded_bits), 8):
        byte = int(encoded_bits[i:i + 8], 2)
        compressed_bytes.append(byte)

    header_data = {
        "freq": freq_dict,
        "padding": padding,
        "total_chars": len(text)
    }
    header_bytes = json.dumps(header_data, ensure_ascii=False).encode("utf-8")
    header_len = len(header_bytes).to_bytes(4, byteorder="big")

    base_name, _ = os.path.splitext(input_path)
    output_path = f"{base_name}_compressed.huff"

    with open(output_path, "wb") as f:
        f.write(header_len)
        f.write(header_bytes)
        f.write(compressed_bytes)

    return output_path


def decompress_huffman(input_path):
    with open(input_path, "rb") as f:
        header_len_bytes = f.read(4)
        if len(header_len_bytes) < 4:
            raise ValueError("Format file .huff tidak valid atau rusak.")

        header_len = int.from_bytes(header_len_bytes, byteorder="big")
        header_bytes = f.read(header_len)
        header_data = json.loads(header_bytes.decode("utf-8"))
        compressed_bytes = f.read()

    freq_dict = header_data["freq"]
    padding = header_data["padding"]
    total_chars = header_data["total_chars"]

    root = _build_huffman_tree(freq_dict)

    bit_string = "".join(f"{byte:08b}" for byte in compressed_bytes)
    if padding > 0:
        bit_string = bit_string[:-padding]

    decoded_chars = []
    if root.left is None and root.right is None:
        decoded_chars = [root.char] * total_chars
    else:
        current_node = root
        for bit in bit_string:
            current_node = current_node.left if bit == "0" else current_node.right
            if current_node.char is not None:
                decoded_chars.append(current_node.char)
                current_node = root
                if len(decoded_chars) == total_chars:
                    break

    base_name, _ = os.path.splitext(input_path)
    clean_name = base_name.replace("_compressed", "")
    output_path = f"{clean_name}_decompressed.txt"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("".join(decoded_chars))

    return output_path