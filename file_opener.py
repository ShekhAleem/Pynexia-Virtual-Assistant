
import os


def open_file(search_name="", extension=None, search_path=None):

    try:
        if search_path is None:
            search_path = os.path.expanduser("~/Documents")

        search_name = search_name.lower().strip()

        if extension:
            extension = extension.lower()

        for root, directories, files in os.walk(search_path):

            directories[:] = [
                folder for folder in directories
                if folder not in ["AppData", "node_modules", "__pycache__"]
            ]

            for file in files:

                file_lower = file.lower()

                name_matches = (
                    not search_name or search_name in file_lower
                )

                extension_matches = (
                    not extension or file_lower.endswith(extension)
                )

                if name_matches and extension_matches:

                    file_path = os.path.join(root, file)

                    os.startfile(file_path)

                    return f"Opening file: {file}"

        return "Sorry, no matching file was found."

    except Exception as e:
        return "File opening error: " + str(e)
