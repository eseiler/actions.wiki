import os
import re
import sys

def process_markdown_file(file_path, base_directory):
    with open(file_path, 'r') as file:
        content = file.read()

    start_marker_pattern = r'<!-- CONTENT:START \((.*?)\) -->'
    end_marker_pattern = r'<!-- CONTENT:END -->'

    start_markers = list(re.finditer(start_marker_pattern, content))
    end_markers = list(re.finditer(end_marker_pattern, content))

    if len(start_markers) != len(end_markers):
        raise ValueError(f"Unmatched markers in file {file_path}")

    new_content = []
    last_end = 0

    for start, end in zip(start_markers, end_markers):
        if start.end() > end.start():
            raise ValueError(f"End marker before start marker in file {file_path}")

        new_content.append(content[last_end:start.start()])
        new_content.append(content[start.start():start.end()] + '\n')

        include_file_path = os.path.join(base_directory, start.group(1))
        if not os.path.exists(include_file_path):
            print(f"Warning: File {include_file_path} does not exist.")
            new_content.append(content[start.end():end.start()])
        else:
            with open(include_file_path, 'r') as include_file:
                include_content = include_file.read()
            # Format the included content as a markdown table
            table_content = "Package | Version\n--- | ---\n"
            for line in include_content.strip().split('\n'):
                package, version = line.split('\t')
                table_content += f"{package} | {version}\n"
            new_content.append(table_content)

        new_content.append(content[end.start():end.end()])
        last_end = end.end()

    new_content.append(content[last_end:])

    with open(file_path, 'w') as file:
        file.write(''.join(new_content))

def main(markdown_directory, base_directory):
    if not os.path.isdir(markdown_directory):
        print(f"Error: {markdown_directory} is not a valid directory.")
        sys.exit(1)

    for filename in os.listdir(markdown_directory):
        if filename.endswith('.md'):
            file_path = os.path.join(markdown_directory, filename)
            try:
                process_markdown_file(file_path, base_directory)
            except Exception as e:
                print(f"Error processing file {file_path}: {e}")
                sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python script.py <markdown_directory> <base_directory>")
        sys.exit(1)
    else:
        main(sys.argv[1], sys.argv[2])
