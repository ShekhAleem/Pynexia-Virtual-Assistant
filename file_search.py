
import os


def search_files(search_name="", extension=None, search_path=None):

    try:
        if search_path is None:
            search_path = os.path.expanduser("~/Documents")

        results = []

        search_name = search_name.lower().strip()

        if extension:
            extension = extension.lower().strip()

            if not extension.startswith("."):
                extension = "." + extension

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
                    full_path = os.path.join(root, file)
                    results.append(full_path)

                    if len(results) >= 10:
                        return results

        return results

    except Exception as e:
        return f"File search error: {str(e)}"
