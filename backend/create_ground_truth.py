"""
Interactive Ground Truth CSV Generator - Multiple People Version
=================================================================
This script helps you create test_images_ground_truth.csv for multiple IDs!
"""

import os
import pandas as pd

# Configuration
TEST_IMAGES_DIR = "./test_images"
OUTPUT_CSV = "test_images_ground_truth.csv"

def get_all_images():
    """Get all image files from test_images directory"""
    image_extensions = ['.jpg', '.jpeg', '.png']
    images = []
    
    for file in sorted(os.listdir(TEST_IMAGES_DIR)):
        if any(file.lower().endswith(ext) for ext in image_extensions):
            images.append(file)
    
    return images

def categorize_images(images):
    """Group images by type"""
    drivers = []
    philhealth = []
    
    for img in images:
        if 'drivers' in img.lower():
            drivers.append(img)
        elif 'philhealth' in img.lower():
            philhealth.append(img)
    
    return sorted(drivers), sorted(philhealth)

def determine_condition(filename):
    """Try to guess condition from filename"""
    filename_lower = filename.lower()
    
    if 'blur' in filename_lower:
        return 'Blurry'
    elif 'tilt' in filename_lower:
        return 'Tilted'
    elif 'dark' in filename_lower or 'poor' in filename_lower:
        return 'PoorLighting'
    elif 'bright' in filename_lower:
        return 'Bright'
    elif 'worn' in filename_lower:
        return 'Worn'
    else:
        return 'Clear'

def main():
    print("="*80)
    print("GROUND TRUTH CSV GENERATOR - MULTIPLE PEOPLE")
    print("="*80)
    print("\nThis will help you create test_images_ground_truth.csv for multiple IDs!")
    print("\n" + "="*80)
    
    # Check if test_images exists
    if not os.path.exists(TEST_IMAGES_DIR):
        print(f"\n❌ Error: {TEST_IMAGES_DIR} folder not found!")
        return
    
    # Get all images
    all_images = get_all_images()
    
    if not all_images:
        print(f"\n❌ No images found in {TEST_IMAGES_DIR}/")
        return
    
    print(f"\n✅ Found {len(all_images)} images in {TEST_IMAGES_DIR}/")
    
    # Categorize
    drivers, philhealth = categorize_images(all_images)
    
    print(f"\n📊 Image breakdown:")
    print(f"   Driver's License images: {len(drivers)}")
    print(f"   PhilHealth images: {len(philhealth)}")
    
    print("\n" + "="*80)
    print("STEP 1: Driver's License Name")
    print("="*80)
    
    csv_data = []
    
    # Handle Driver's License (1 person)
    if drivers:
        print(f"\n📋 You have {len(drivers)} Driver's License images")
        print(f"   First file: {drivers[0]}")
        print(f"   Last file: {drivers[-1]}")
        print(f"\n💡 All {len(drivers)} images are of the SAME driver's license")
        print(f"   Full path to view: {TEST_IMAGES_DIR}/{drivers[0]}")
        
        drivers_name = input(f"\n   Name on this Driver's License: ").strip()
        
        if not drivers_name:
            print("   ⚠️  No name entered, using placeholder")
            drivers_name = "DRIVER LICENSE NAME"
        
        print(f"   ✅ Saved: {drivers_name}")
        print(f"   📝 Applying to all {len(drivers)} driver's license images...")
        
        # Add all driver's license entries
        for img in drivers:
            csv_data.append({
                'filename': img,
                'id_type': 'DriversLicense',
                'condition': determine_condition(img),
                'expected_name': drivers_name,
                'notes': 'Driver License variation'
            })
    
    # Handle PhilHealth (2 people)
    if philhealth:
        print("\n" + "="*80)
        print("STEP 2: PhilHealth IDs (2 people)")
        print("="*80)
        
        total_philhealth = len(philhealth)
        half = total_philhealth // 2
        
        # First person (first half)
        first_half = philhealth[:half]
        print(f"\n📋 FIRST PhilHealth ID")
        print(f"   Images: {first_half[0]} to {first_half[-1]}")
        print(f"   Count: {len(first_half)} images")
        print(f"   Full path to view: {TEST_IMAGES_DIR}/{first_half[0]}")
        
        philhealth_name_1 = input(f"\n   Name on FIRST PhilHealth ID: ").strip()
        
        if not philhealth_name_1:
            print("   ⚠️  No name entered, using placeholder")
            philhealth_name_1 = "PHILHEALTH PERSON 1"
        
        print(f"   ✅ Saved: {philhealth_name_1}")
        print(f"   📝 Applying to first {len(first_half)} PhilHealth images...")
        
        # Add first half entries
        for img in first_half:
            csv_data.append({
                'filename': img,
                'id_type': 'PhilHealth',
                'condition': determine_condition(img),
                'expected_name': philhealth_name_1,
                'notes': 'PhilHealth Person 1 variation'
            })
        
        # Second person (second half)
        second_half = philhealth[half:]
        print(f"\n📋 SECOND PhilHealth ID")
        print(f"   Images: {second_half[0]} to {second_half[-1]}")
        print(f"   Count: {len(second_half)} images")
        print(f"   Full path to view: {TEST_IMAGES_DIR}/{second_half[0]}")
        
        philhealth_name_2 = input(f"\n   Name on SECOND PhilHealth ID: ").strip()
        
        if not philhealth_name_2:
            print("   ⚠️  No name entered, using placeholder")
            philhealth_name_2 = "PHILHEALTH PERSON 2"
        
        print(f"   ✅ Saved: {philhealth_name_2}")
        print(f"   📝 Applying to last {len(second_half)} PhilHealth images...")
        
        # Add second half entries
        for img in second_half:
            csv_data.append({
                'filename': img,
                'id_type': 'PhilHealth',
                'condition': determine_condition(img),
                'expected_name': philhealth_name_2,
                'notes': 'PhilHealth Person 2 variation'
            })
    
    # Create DataFrame and save
    print("\n" + "="*80)
    print("STEP 3: Generating CSV...")
    print("="*80)
    
    df = pd.DataFrame(csv_data)
    df.to_csv(OUTPUT_CSV, index=False)
    
    print(f"\n✅ Created {OUTPUT_CSV} with {len(csv_data)} entries!")
    
    # Show summary
    print("\n" + "="*80)
    print("SUMMARY:")
    print("="*80)
    
    if drivers:
        print(f"\n📄 Driver's License ({len(drivers)} images):")
        print(f"   Name: {drivers_name}")
        print(f"   Files: {drivers[0]} to {drivers[-1]}")
    
    if philhealth:
        print(f"\n🏥 PhilHealth Person 1 ({len(first_half)} images):")
        print(f"   Name: {philhealth_name_1}")
        print(f"   Files: {first_half[0]} to {first_half[-1]}")
        
        print(f"\n🏥 PhilHealth Person 2 ({len(second_half)} images):")
        print(f"   Name: {philhealth_name_2}")
        print(f"   Files: {second_half[0]} to {second_half[-1]}")
    
    # Show preview
    print("\n" + "="*80)
    print("PREVIEW (sample rows):")
    print("="*80)
    
    # Show first few of each type
    print("\nDriver's License samples:")
    print(df[df['id_type'] == 'DriversLicense'].head(3).to_string(index=False))
    
    print("\nPhilHealth Person 1 samples:")
    ph1_df = df[(df['id_type'] == 'PhilHealth') & (df['expected_name'] == philhealth_name_1)]
    print(ph1_df.head(3).to_string(index=False))
    
    print("\nPhilHealth Person 2 samples:")
    ph2_df = df[(df['id_type'] == 'PhilHealth') & (df['expected_name'] == philhealth_name_2)]
    print(ph2_df.head(3).to_string(index=False))
    
    print("\n" + "="*80)
    print("✅ SUCCESS!")
    print("="*80)
    print(f"\n📁 File saved: {OUTPUT_CSV}")
    print(f"📊 Total entries: {len(csv_data)}")
    print(f"\n💡 Next step: Run the OCR test!")
    print(f"   python test1_ocr_actual.py")
    print("\n" + "="*80)
    
    # Ask if they want to review
    review = input("\nWould you like to open the CSV file? (y/n): ").strip().lower()
    if review == 'y':
        try:
            os.startfile(OUTPUT_CSV)  # Windows
        except:
            print(f"   Please open {OUTPUT_CSV} manually to review")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()