import os
import shutil

def move_files(src_dir, dest_dir, extensions):
    # Ensure destination directory exists
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)
    # Loop through the files in the source directory (not subdirectories)
    for item in os.listdir(src_dir):
        item_path = os.path.join(src_dir, item)
        # Check if it's a file and matches the extensions
        if os.path.isfile(item_path) and item.endswith(extensions):
            shutil.move(item_path, dest_dir)

def delete_folder(folder):
    # Check if folder exists and then remove it
    if os.path.exists(folder):
        shutil.rmtree(folder)

def cleanup_everything():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(script_dir, 'testing/')
    dest_subdir = "logs/"
    dest_dir = os.path.join(script_dir, dest_subdir)
    move_files(src_dir, dest_dir, extensions=('.csv', '.xlsx'))
    delete_folder(src_dir)
    print(f"Cleanup complete. Files moved to '{dest_dir}'.")