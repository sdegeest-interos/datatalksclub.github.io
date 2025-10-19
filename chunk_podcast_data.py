#!/usr/bin/env python3
"""
Temporary script to chunk podcast data by paragraphs.
Chunk size: 30 paragraphs
Overlap: 15 paragraphs
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any

def extract_paragraphs_from_markdown(file_path: str) -> List[str]:
    """Extract paragraphs from a markdown file, skipping YAML frontmatter."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by YAML frontmatter (--- markers)
    parts = content.split('---', 2)
    if len(parts) >= 3:
        # Skip YAML frontmatter, get the markdown content
        markdown_content = parts[2].strip()
    else:
        markdown_content = content
    
    # Split into paragraphs (double newlines)
    paragraphs = [p.strip() for p in markdown_content.split('\n\n') if p.strip()]
    
    # Filter out very short paragraphs (likely headers or metadata)
    paragraphs = [p for p in paragraphs if len(p) > 20]
    
    return paragraphs

def chunk_paragraphs(paragraphs: List[str], chunk_size: int = 30, overlap: int = 15) -> List[List[str]]:
    """Chunk paragraphs with specified size and overlap."""
    chunks = []
    
    if len(paragraphs) <= chunk_size:
        return [paragraphs]
    
    start = 0
    while start < len(paragraphs):
        end = min(start + chunk_size, len(paragraphs))
        chunk = paragraphs[start:end]
        chunks.append(chunk)
        
        # Move start position with overlap
        start += chunk_size - overlap
        
        # Break if we've covered all paragraphs
        if end == len(paragraphs):
            break
    
    return chunks

def process_podcast_directory(directory_path: str) -> Dict[str, Any]:
    """Process all podcast files in the directory."""
    podcast_dir = Path(directory_path)
    results = {
        'total_files': 0,
        'total_paragraphs': 0,
        'total_chunks': 0,
        'file_details': []
    }
    
    # Get all markdown files in the podcast directory
    podcast_files = list(podcast_dir.glob('*.md'))
    
    for file_path in podcast_files:
        if file_path.name.startswith('_'):  # Skip template files
            continue
            
        try:
            paragraphs = extract_paragraphs_from_markdown(str(file_path))
            chunks = chunk_paragraphs(paragraphs, chunk_size=30, overlap=15)
            
            file_info = {
                'filename': file_path.name,
                'paragraphs': len(paragraphs),
                'chunks': len(chunks)
            }
            
            results['file_details'].append(file_info)
            results['total_files'] += 1
            results['total_paragraphs'] += len(paragraphs)
            results['total_chunks'] += len(chunks)
            
        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")
    
    return results

def main():
    """Main function to process podcast data and report results."""
    podcast_dir = "/Users/ddegeest/my-code-projects/datatalksclub.github.io/_podcast"
    
    print("Processing podcast data...")
    print(f"Directory: {podcast_dir}")
    print(f"Chunk size: 30 paragraphs")
    print(f"Overlap: 15 paragraphs")
    print("-" * 50)
    
    results = process_podcast_directory(podcast_dir)
    
    print(f"Total files processed: {results['total_files']}")
    print(f"Total paragraphs: {results['total_paragraphs']}")
    print(f"Total chunks created: {results['total_chunks']}")
    print("-" * 50)
    
    # Show some file details
    print("File details (first 10 files):")
    for i, file_info in enumerate(results['file_details'][:10]):
        print(f"  {file_info['filename']}: {file_info['paragraphs']} paragraphs → {file_info['chunks']} chunks")
    
    if len(results['file_details']) > 10:
        print(f"  ... and {len(results['file_details']) - 10} more files")
    
    print("-" * 50)
    print(f"ANSWER: {results['total_chunks']} chunks created from {results['total_files']} podcast files")

if __name__ == "__main__":
    main()
