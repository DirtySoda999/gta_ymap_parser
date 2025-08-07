#!/usr/bin/env python3

import os
import sys
import csv
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Tuple


class YMAPParser:
    """Parser for GTA V YMAP files to extract props, car generators, and AI paths."""

    def __init__(self, file_path: str = None):
        """Initialize the YMAP parser.

        Args:
            file_path: Path to the YMAP file to parse
        """
        self.file_path = file_path
        self.root = None
        self.props = []
        self.car_generators = []
        self.ai_paths = []
        self.namespaces = {}
        
        if file_path:
            self.parse_file(file_path)

    def parse_file(self, file_path: str) -> None:
        """Parse a YMAP file.

        Args:
            file_path: Path to the YMAP file to parse
        """
        try:
            # Try to parse the file directly
            tree = ET.parse(file_path)
            self.root = tree.getroot()
            self._extract_namespaces()
            self._parse_entities()
        except ET.ParseError as e:
            print(f"Error parsing XML file: {e}")
            sys.exit(1)
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            sys.exit(1)

    def parse_string(self, xml_string: str) -> None:
        """Parse a YMAP XML string.

        Args:
            xml_string: YMAP XML content as a string
        """
        try:
            self.root = ET.fromstring(xml_string)
            self._extract_namespaces()
            self._parse_entities()
        except ET.ParseError as e:
            print(f"Error parsing XML string: {e}")
            sys.exit(1)

    def _extract_namespaces(self) -> None:
        """Extract namespaces from the XML root."""
        if self.root is None:
            return
            
        # Extract namespaces from the root element
        for key, value in self.root.attrib.items():
            if key.startswith('{') or key.startswith('xmlns:'):
                self.namespaces[key] = value

    def _parse_entities(self) -> None:
        """Parse entities from the YMAP file."""
        if self.root is None:
            return
            
        # Clear previous data
        self.props = []
        self.car_generators = []
        self.ai_paths = []
        
        # Find entities section
        entities = self.root.find('entities')
        if entities is None:
            print("No entities found in the YMAP file.")
            return
            
        # Process each entity
        for entity in entities.findall('CEntityDef'):
            # Extract entity data
            entity_data = self._extract_entity_data(entity)
            
            # Determine entity type and add to appropriate list
            if self._is_prop(entity):
                self.props.append(entity_data)
            
        # Find car generators section
        car_gens = self.root.find('carGenerators')
        if car_gens is not None:
            for car_gen in car_gens.findall('Item'):
                car_gen_data = self._extract_car_generator_data(car_gen)
                self.car_generators.append(car_gen_data)
                
        # AI paths are typically in YND files, not YMAP files
        # This is a placeholder for future implementation if needed

    def _extract_entity_data(self, entity: ET.Element) -> Dict[str, Any]:
        """Extract data from an entity element.

        Args:
            entity: The entity XML element

        Returns:
            Dictionary containing entity data
        """
        data = {}
        
        # Extract basic entity properties
        data['archetype_name'] = entity.findtext('archetypeName', '')
        
        # Extract position
        position = entity.find('position')
        if position is not None:
            data['position_x'] = float(position.get('x', '0'))
            data['position_y'] = float(position.get('y', '0'))
            data['position_z'] = float(position.get('z', '0'))
        
        # Extract rotation
        rotation = entity.find('rotation')
        if rotation is not None:
            data['rotation_x'] = float(rotation.get('x', '0'))
            data['rotation_y'] = float(rotation.get('y', '0'))
            data['rotation_z'] = float(rotation.get('z', '0'))
            data['rotation_w'] = float(rotation.get('w', '0'))
        
        # Extract flags
        flags_elem = entity.find('flags')
        if flags_elem is not None:
            data['flags'] = int(flags_elem.get('value', '0'))
        
        # Extract other properties
        for child in entity:
            if child.tag not in ['archetypeName', 'position', 'rotation', 'flags']:
                # Handle special cases
                if len(child) == 0 and len(child.attrib) == 1 and 'value' in child.attrib:
                    data[child.tag] = child.get('value')
                elif len(child) == 0 and child.text:
                    data[child.tag] = child.text
        
        return data

    def _extract_car_generator_data(self, car_gen: ET.Element) -> Dict[str, Any]:
        """Extract data from a car generator element.

        Args:
            car_gen: The car generator XML element

        Returns:
            Dictionary containing car generator data
        """
        data = {}
        
        # Extract car generator properties
        for child in car_gen:
            if len(child) == 0 and len(child.attrib) == 1 and 'value' in child.attrib:
                data[child.tag] = child.get('value')
            elif len(child) == 0 and child.text:
                data[child.tag] = child.text
            elif child.tag == 'position':
                data['position_x'] = float(child.get('x', '0'))
                data['position_y'] = float(child.get('y', '0'))
                data['position_z'] = float(child.get('z', '0'))
            elif child.tag == 'carModel':
                data['car_model'] = child.text if child.text else ''
            elif child.tag == 'flags':
                data['flags'] = int(child.get('value', '0'))
        
        return data

    def _is_prop(self, entity: ET.Element) -> bool:
        """Determine if an entity is a prop.

        Args:
            entity: The entity XML element

        Returns:
            True if the entity is a prop, False otherwise
        """
        # In YMAP files, most entities are props
        # This is a simple check that can be refined based on specific criteria
        return entity.find('archetypeName') is not None

    def filter_props(self, name_filter: str = None, region: Tuple[float, float, float, float, float, float] = None) -> List[Dict[str, Any]]:
        """Filter props by name and/or region.

        Args:
            name_filter: String to filter prop names by (case-insensitive substring match)
            region: Tuple of (min_x, min_y, min_z, max_x, max_y, max_z) defining a region

        Returns:
            List of filtered props
        """
        filtered_props = self.props
        
        # Filter by name if specified
        if name_filter:
            name_filter = name_filter.lower()
            filtered_props = [prop for prop in filtered_props 
                             if 'archetype_name' in prop and name_filter in prop['archetype_name'].lower()]
        
        # Filter by region if specified
        if region and len(region) == 6:
            min_x, min_y, min_z, max_x, max_y, max_z = region
            filtered_props = [prop for prop in filtered_props 
                             if 'position_x' in prop and 'position_y' in prop and 'position_z' in prop and
                             min_x <= prop['position_x'] <= max_x and
                             min_y <= prop['position_y'] <= max_y and
                             min_z <= prop['position_z'] <= max_z]
        
        return filtered_props

    def filter_car_generators(self, model_filter: str = None, region: Tuple[float, float, float, float, float, float] = None) -> List[Dict[str, Any]]:
        """Filter car generators by model and/or region.

        Args:
            model_filter: String to filter car models by (case-insensitive substring match)
            region: Tuple of (min_x, min_y, min_z, max_x, max_y, max_z) defining a region

        Returns:
            List of filtered car generators
        """
        filtered_car_gens = self.car_generators
        
        # Filter by model if specified
        if model_filter:
            model_filter = model_filter.lower()
            filtered_car_gens = [car_gen for car_gen in filtered_car_gens 
                               if 'car_model' in car_gen and model_filter in car_gen['car_model'].lower()]
        
        # Filter by region if specified
        if region and len(region) == 6:
            min_x, min_y, min_z, max_x, max_y, max_z = region
            filtered_car_gens = [car_gen for car_gen in filtered_car_gens 
                               if 'position_x' in car_gen and 'position_y' in car_gen and 'position_z' in car_gen and
                               min_x <= car_gen['position_x'] <= max_x and
                               min_y <= car_gen['position_y'] <= max_y and
                               min_z <= car_gen['position_z'] <= max_z]
        
        return filtered_car_gens

    def export_to_csv(self, output_file: str, data_type: str = 'props', filtered_data: List[Dict[str, Any]] = None) -> None:
        """Export data to a CSV file.

        Args:
            output_file: Path to the output CSV file
            data_type: Type of data to export ('props', 'car_generators', or 'ai_paths')
            filtered_data: Pre-filtered data to export (if None, exports all data of the specified type)
        """
        if data_type not in ['props', 'car_generators', 'ai_paths']:
            print(f"Invalid data type: {data_type}. Must be 'props', 'car_generators', or 'ai_paths'.")
            return
        
        # Determine which data to export
        if filtered_data is not None:
            data = filtered_data
        elif data_type == 'props':
            data = self.props
        elif data_type == 'car_generators':
            data = self.car_generators
        elif data_type == 'ai_paths':
            data = self.ai_paths
        else:
            data = []
        
        if not data:
            print(f"No {data_type} data to export.")
            return
        
        try:
            # Get all unique keys from the data
            all_keys = set()
            for item in data:
                all_keys.update(item.keys())
            
            # Sort keys for consistent output
            fieldnames = sorted(all_keys)
            
            # Write data to CSV
            with open(output_file, 'w', newline='') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for item in data:
                    writer.writerow(item)
            
            print(f"Exported {len(data)} {data_type} to {output_file}")
        
        except Exception as e:
            print(f"Error exporting to CSV: {e}")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Parse GTA V YMAP files and extract props, car generators, and AI paths.')
    
    parser.add_argument('file', help='Path to the YMAP file to parse')
    parser.add_argument('--output', '-o', help='Path to the output CSV file')
    parser.add_argument('--type', '-t', choices=['props', 'car_generators', 'ai_paths'], 
                        default='props', help='Type of data to extract (default: props)')
    parser.add_argument('--filter', '-f', help='Filter by name/model (case-insensitive substring match)')
    parser.add_argument('--region', '-r', nargs=6, type=float, metavar=('MIN_X', 'MIN_Y', 'MIN_Z', 'MAX_X', 'MAX_Y', 'MAX_Z'),
                        help='Filter by region (min_x min_y min_z max_x max_y max_z)')
    
    return parser.parse_args()


def main():
    """Main function."""
    args = parse_args()
    
    # Parse the YMAP file
    parser = YMAPParser(args.file)
    
    # Filter data based on command line arguments
    if args.type == 'props':
        filtered_data = parser.filter_props(args.filter, args.region)
    elif args.type == 'car_generators':
        filtered_data = parser.filter_car_generators(args.filter, args.region)
    else:  # ai_paths
        filtered_data = []
        print("AI paths extraction is not yet implemented.")
    
    # Print summary
    print(f"Found {len(filtered_data)} {args.type} matching the filter criteria.")
    
    # Export to CSV if output file is specified
    if args.output:
        parser.export_to_csv(args.output, args.type, filtered_data)
    else:
        # Print the first few items
        max_items = min(5, len(filtered_data))
        for i in range(max_items):
            print(f"\nItem {i+1}:")
            for key, value in filtered_data[i].items():
                print(f"  {key}: {value}")
        
        if len(filtered_data) > max_items:
            print(f"\n... and {len(filtered_data) - max_items} more items.")
            print("Use --output to export all items to a CSV file.")


if __name__ == '__main__':
    main()