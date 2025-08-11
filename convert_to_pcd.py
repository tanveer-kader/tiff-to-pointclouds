import numpy as np
import cv2
import open3d as o3d
import os
from glob import glob
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def depth_to_point_cloud(depth_image_path, camera_intrinsics=None, depth_scale=1000.0):
    """
    Convert TIFF depth image to point cloud
    
    Args:
        depth_image_path: Path to TIFF depth image
        camera_intrinsics: Camera intrinsic parameters (fx, fy, cx, cy)
        depth_scale: Scale factor to convert depth values to meters (default: 1000 for mm to m)
    
    Returns:
        Open3D point cloud object or None if conversion fails
    """
    try:
        # Read TIFF depth image
        depth_image = cv2.imread(depth_image_path, cv2.IMREAD_UNCHANGED)
        
        if depth_image is None:
            logger.error(f"Failed to load image: {depth_image_path}")
            return None
        
        height, width = depth_image.shape
        
        # If no intrinsics provided, use default values
        if camera_intrinsics is None:
            fx = fy = width  # Approximate focal length
            cx, cy = width // 2, height // 2
        else:
            fx, fy, cx, cy = camera_intrinsics
        
        # Create coordinate grids
        u, v = np.meshgrid(np.arange(width), np.arange(height))
        
        # Convert depth to real-world coordinates
        z = depth_image.astype(np.float32) / depth_scale
        x = (u - cx) * z / fx
        y = (v - cy) * z / fy
        
        # Create point cloud
        points = np.stack([x, y, z], axis=-1)
        points = points.reshape(-1, 3)
        
        # Remove invalid points (depth = 0)
        valid_mask = points[:, 2] > 0
        points = points[valid_mask]
        
        if len(points) == 0:
            logger.warning(f"No valid points found in image: {depth_image_path}")
            return None
        
        # Create Open3D point cloud
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(points)
        
        return pcd
        
    except Exception as e:
        logger.error(f"Error processing {depth_image_path}: {str(e)}")
        return None

def convert_folder(input_folder, output_folder, camera_intrinsics=None, depth_scale=1000.0):
    """
    Convert all TIFF files in a folder to PCD format
    
    Args:
        input_folder: Path to folder containing TIFF files
        output_folder: Path to output folder for PCD files
        camera_intrinsics: Camera intrinsic parameters
        depth_scale: Scale factor for depth conversion
    
    Returns:
        Tuple of (success_count, total_count)
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Find all TIFF files (only .tiff extension)
    tiff_files = glob(os.path.join(input_folder, "*.tiff"))
    
    if not tiff_files:
        logger.warning(f"No TIFF files found in {input_folder}")
        return 0, 0
    
    success_count = 0
    
    for file_path in tiff_files:
        try:
            # Extract filename without extension
            filename = Path(file_path).stem
            output_path = os.path.join(output_folder, f"{filename}.pcd")
            
            # Skip if output file already exists (optional)
            if os.path.exists(output_path):
                logger.info(f"Skipping {filename} - PCD file already exists")
                success_count += 1
                continue
            
            # Convert to point cloud
            logger.info(f"Processing {filename}...")
            point_cloud = depth_to_point_cloud(file_path, camera_intrinsics, depth_scale)
            
            if point_cloud is not None:
                # Save PCD file
                success = o3d.io.write_point_cloud(output_path, point_cloud)
                if success:
                    logger.info(f"Successfully converted {filename}")
                    success_count += 1
                else:
                    logger.error(f"Failed to save PCD file: {output_path}")
            else:
                logger.error(f"Failed to convert {filename}")
                
        except Exception as e:
            logger.error(f"Unexpected error processing {file_path}: {str(e)}")
    
    return success_count, len(tiff_files)

def main():
    """
    Main function to convert TIFF depth images to PCD point clouds
    """
    # Configuration - Update these paths to match your folder structure
    base_input_dir = "images"  # or "./images" if in current directory
    base_output_dir = "converted_images_pcd"  # Output folder for PCD files
    
    # Optional: Define camera intrinsics if you have them
    # camera_intrinsics = (fx, fy, cx, cy)  # Uncomment and set values if needed
    camera_intrinsics = None
    
    # Optional: Adjust depth scale (1000 for mm to m, 1 if already in meters)
    depth_scale = 1000.0
    
    # Folders to process
    folders = ["passed", "failed"]
    
    total_success = 0
    total_files = 0
    
    logger.info("Starting TIFF to PCD conversion...")
    
    for folder in folders:
        input_folder = os.path.join(base_input_dir, folder)
        output_folder = os.path.join(base_output_dir, folder)
        
        if not os.path.exists(input_folder):
            logger.warning(f"Input folder does not exist: {input_folder}")
            continue
        
        logger.info(f"Processing folder: {folder}")
        success, total = convert_folder(input_folder, output_folder, camera_intrinsics, depth_scale)
        
        logger.info(f"Folder '{folder}': {success}/{total} files converted successfully")
        total_success += success
        total_files += total
    
    logger.info(f"Conversion complete! Total: {total_success}/{total_files} files converted successfully")

if __name__ == "__main__":
    main()