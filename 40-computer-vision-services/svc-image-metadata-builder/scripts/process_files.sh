#!/bin/bash

# Set the root directory
directory="runs/outputs"

# Find all JSON files in the directory and its subdirectories and change permissions to 777
find "$directory" -type f -name "*.json" -exec chmod 777 {} \;

echo "Permissions for all JSON files in '$directory' and its subdirectories have been changed to 777."
