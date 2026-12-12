import zipfile
import os
import shutil

def setup_data():
    base_dir = "c:/Users/DELL/OneDrive/Desktop/ML project"
    data_dir = os.path.join(base_dir, "data")
    
    # Create data directories
    os.makedirs(os.path.join(data_dir, "brain_tumor", "yes"), exist_ok=True)
    os.makedirs(os.path.join(data_dir, "brain_tumor", "no"), exist_ok=True)
    
    # Extract zips
    zips = ["archive.zip", "archive (1).zip"]
    
    for z in zips:
        zip_path = os.path.join(base_dir, z)
        if os.path.exists(zip_path):
            print(f"Extracting {z}...")
            extract_dir = os.path.join(base_dir, f"temp_{z.split('.')[0]}")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Walk through extracted files to organize them
            for root, dirs, files in os.walk(extract_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    
                    if file.lower().endswith(".csv"):
                        # This is likely the stroke dataset
                        shutil.move(file_path, os.path.join(data_dir, "stroke_data.csv"))
                    elif file.lower().endswith((".jpg", ".png", ".jpeg")):
                        # Be very careful about 'yes' and 'no' to prevent overlap
                        lower_root = os.path.basename(root).lower()
                        lower_file = file.lower()
                        
                        # If it's explicitly in a 'yes' or 'no' folder
                        if lower_root == "yes":
                            shutil.move(file_path, os.path.join(data_dir, "brain_tumor", "yes", file))
                        elif lower_root == "no":
                            shutil.move(file_path, os.path.join(data_dir, "brain_tumor", "no", file))
                        # Or check filenames (e.g. 'Y1.jpg' vs 'no 1.jpeg')
                        elif "no" in lower_file or "n" in lower_file.replace(".jpg","").replace(".jpeg","").replace(".png",""):
                            if not os.path.exists(os.path.join(data_dir, "brain_tumor", "no", file)):
                                shutil.move(file_path, os.path.join(data_dir, "brain_tumor", "no", file))
                        elif "y" in lower_file or "yes" in lower_file:
                            if not os.path.exists(os.path.join(data_dir, "brain_tumor", "yes", file)):
                                shutil.move(file_path, os.path.join(data_dir, "brain_tumor", "yes", file))
            
            # Clean up temp dir
            shutil.rmtree(extract_dir)
            print(f"Cleaned up temp directory for {z}")

    print("Data setup complete!")

if __name__ == "__main__":
    setup_data()
