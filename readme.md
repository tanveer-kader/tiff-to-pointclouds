# TIFF to Point Cloud Converter

A simple Docker-based tool to convert TIFF depth images to PLY and PCD point cloud formats.

## Project Structure

```
project/
├── dockerfile
├── docker-compose.yml
├── requirements.txt
├── convert_to_ply.py          # TIFF → PLY converter
├── convert_to_pcd.py          # TIFF → PCD converter
├── images/                    # Input folder
│   ├── passed/               # Put your .tiff files here
│   └── failed/               # Put your .tiff files here
├── converted_images_ply/      # PLY output (auto-created)
└── converted_images_pcd/      # PCD output (auto-created)
```

## Usage

1. **Start the Docker container:**
   ```bash
   docker-compose up --build
   ```

2. **Access the container:**
   ```bash
   docker exec -it tifftoply bash
   ```

3. **Convert TIFF to PLY:**
   ```bash
   python convert_to_ply.py
   ```

4. **Convert TIFF to PCD:**
   ```bash
   python convert_to_pcd.py
   ```

## Input & Output

- **Input**: Place `.tiff` files in `images/passed/` and `images/failed/`
- **Output**: Converted files appear in `converted_images_ply/` or `converted_images_pcd/`
- **Format**: Same filename, different extension (`.tiff` → `.ply` or `.pcd`)
