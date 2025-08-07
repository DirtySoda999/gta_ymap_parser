# GTA YMAP Parser

## What It Is
A comprehensive parser for GTA V YMAP files that extracts props, car generators, and AI paths from map data files. Essential tool for GTA V map modding and analysis.

## What It Can Do
* Parse GTA V YMAP files (XML format)
* Extract props with positions, rotations, and model information
* Extract car generators and their spawn data
* Extract AI paths and navigation data
* Handle XML namespaces properly
* Filter data by name patterns and geographical regions
* Export parsed data to CSV format for analysis
* Support for both file and string input

## How To Use

### Basic Usage
```bash
python gta_ymap_parser.py path/to/your/file.ymap
```

### Requirements
* Python 3.6+
* No external dependencies (uses built in xml.etree.ElementTree)
* Valid YMAP file from GTA V

### Command Line Options
```bash
python gta_ymap_parser.py input.ymap --output props.csv
python gta_ymap_parser.py input.ymap --filter "tree" --region "0,0,1000,1000"
```

### What It Creates
* CSV files with extracted prop data
* Console output showing parsing progress
* Detailed prop information including coordinates and models

### Example Usage in Code
```python
from gta_ymap_parser import YMAPParser

parser = YMAPParser('sample.ymap')
props = parser.get_props_by_name('tree')
car_gens = parser.get_car_generators()
```

### Output Format
CSV files contain:
* Prop name and hash
* X, Y, Z coordinates
* Rotation values
* Model information
* Additional metadata

### Tips
* YMAP files are found in GTA V installation or mod folders
* Use filters to focus on specific prop types
* Region filtering helps with large maps
* Output can be imported into spreadsheet applications
* Essential for map analysis and prop placement

### Troubleshooting
* Ensure YMAP file is valid XML format
* Check file permissions for both input and output
* Some modded YMAP files may have non standard formats
* Use a text editor to verify YMAP file structure if parsing fails