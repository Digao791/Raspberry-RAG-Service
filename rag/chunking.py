import re

HEADING = re.compile(r"\d+(\.|\.\d+) [A-Z].*[^.\s]")

def chunk_by_section(pages : list[dict]) -> list[dict]:
    chunks = []
    current = None

    def close(chunk):
        text = "\n".join(chunk["lines"]).strip()
        if text:
            chunks.append({"section" : chunk["section"],
                           "page"    : chunk["page"],
                           "text"    : text
            })

    for page in pages:
        for line in page["text"].splitlines():
            if HEADING.fullmatch(line):
                if current:
                    close(current)

                current = {"section" : line, 
                            "page" : page["page"], 
                            "lines" : []}
            elif current:
                current["lines"].append(line)

    if current:
        close(current)

    return chunks


def split_large(chunks : list[dict], 
                max_chars : int = 1500, overlap_lines : int = 2) -> list[dict]:

    result = []
    for chunk in chunks:
        if len(chunk["text"]) <= max_chars:
            result.append({**chunk, "part" : 1})
            continue

        part_lines, size, part = [], 0, 1
        for line in chunk["text"].splitlines():
            if part_lines and size + len(line) + 1 > max_chars:
                result.append({**chunk, "part" : part, "text" : "\n".join(part_lines)})
                part += 1
                part_lines = part_lines[-overlap_lines:]
                size = sum(len(l) + 1 for l in part_lines)
                
            part_lines.append(line)
            size += len(line) + 1
            
        if part_lines:
            result.append({**chunk, "part" : part, "text" : "\n".join(part_lines)})
    return result