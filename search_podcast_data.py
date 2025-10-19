#!/usr/bin/env python3
"""
Script to index podcast data and search for episodes.
Since MinSearch is a JavaScript library and npm isn't available,
I'll create a Python implementation with text search capabilities.
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple
from collections import defaultdict
import frontmatter

class PodcastIndexer:
    def __init__(self):
        self.episodes = []
        self.index = defaultdict(list)  # word -> list of episode indices
        
    def extract_content_from_markdown(self, file_path: str) -> Dict[str, Any]:
        """Extract content from a markdown file with frontmatter."""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse frontmatter
        post = frontmatter.loads(content)
        
        # Get the markdown content (without frontmatter)
        markdown_content = post.content
        
        # Extract basic info
        episode_info = {
            'filename': Path(file_path).name,
            'title': post.get('title', ''),
            'short': post.get('short', ''),
            'season': post.get('season', ''),
            'episode': post.get('episode', ''),
            'guests': post.get('guests', []),
            'content': markdown_content,
            'full_text': markdown_content.lower()
        }
        
        return episode_info
    
    def build_index(self, podcast_dir: str):
        """Build search index from all podcast files."""
        podcast_path = Path(podcast_dir)
        
        print(f"Indexing podcast files from: {podcast_dir}")
        
        for file_path in podcast_path.glob('*.md'):
            if file_path.name.startswith('_'):  # Skip template files
                continue
                
            try:
                episode = self.extract_content_from_markdown(str(file_path))
                episode_index = len(self.episodes)
                self.episodes.append(episode)
                
                # Index all words in the content
                words = self.extract_words(episode['full_text'])
                for word in words:
                    self.index[word].append(episode_index)
                    
            except Exception as e:
                print(f"Error processing {file_path.name}: {e}")
        
        print(f"Indexed {len(self.episodes)} episodes")
        print(f"Index contains {len(self.index)} unique words")
    
    def extract_words(self, text: str) -> List[str]:
        """Extract words from text for indexing."""
        # Remove markdown formatting
        text = re.sub(r'[#*_`\[\]()]', ' ', text)
        # Extract words (alphanumeric sequences)
        words = re.findall(r'\b[a-zA-Z0-9]+\b', text.lower())
        # Filter out very short words
        words = [w for w in words if len(w) >= 3]
        return words
    
    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for episodes containing the query."""
        query_words = self.extract_words(query.lower())
        
        if not query_words:
            return []
        
        # Score episodes based on word matches
        episode_scores = defaultdict(int)
        
        for word in query_words:
            if word in self.index:
                for episode_idx in self.index[word]:
                    episode_scores[episode_idx] += 1
        
        # Sort by score (number of matching words)
        sorted_episodes = sorted(episode_scores.items(), key=lambda x: x[1], reverse=True)
        
        results = []
        for episode_idx, score in sorted_episodes[:limit]:
            episode = self.episodes[episode_idx]
            results.append({
                'episode': episode,
                'score': score,
                'season': episode.get('season', ''),
                'episode_num': episode.get('episode', ''),
                'title': episode.get('title', ''),
                'filename': episode.get('filename', '')
            })
        
        return results
    
    def find_first_episode(self, query: str) -> Dict[str, Any]:
        """Find the first episode (by season/episode number) that matches the query."""
        results = self.search(query, limit=50)  # Get more results to find the earliest
        
        if not results:
            return None
        
        # Sort by season and episode number to find the earliest
        def get_sort_key(result):
            season = result['season']
            episode_num = result['episode_num']
            try:
                season_int = int(season) if season else 0
                episode_int = int(episode_num) if episode_num else 0
                return (season_int, episode_int)
            except (ValueError, TypeError):
                return (999, 999)  # Put invalid episodes at the end
        
        sorted_results = sorted(results, key=get_sort_key)
        return sorted_results[0] if sorted_results else None

def main():
    """Main function to index and search podcast data."""
    podcast_dir = "/Users/ddegeest/my-code-projects/datatalksclub.github.io/_podcast"
    
    # Create indexer and build index
    indexer = PodcastIndexer()
    indexer.build_index(podcast_dir)
    
    # Search for the specific query
    query = "how do I make money with AI?"
    print(f"\nSearching for: '{query}'")
    print("-" * 50)
    
    # Find the first episode
    first_episode = indexer.find_first_episode(query)
    
    if first_episode:
        episode = first_episode['episode']
        print(f"FIRST EPISODE FOUND:")
        print(f"Season: {first_episode['season']}")
        print(f"Episode: {first_episode['episode_num']}")
        print(f"Title: {first_episode['title']}")
        print(f"Filename: {first_episode['filename']}")
        print(f"Score: {first_episode['score']} matching words")
        print(f"Guests: {episode.get('guests', [])}")
        print("-" * 50)
        
        # Show a snippet of the content
        content = episode['content']
        if len(content) > 500:
            content = content[:500] + "..."
        print(f"Content snippet:\n{content}")
        
    else:
        print("No episodes found matching the query.")
    
    # Also show top 5 results for context
    print(f"\nTop 5 results for '{query}':")
    print("-" * 50)
    top_results = indexer.search(query, limit=5)
    for i, result in enumerate(top_results, 1):
        print(f"{i}. S{result['season']}E{result['episode_num']}: {result['title']} (score: {result['score']})")

if __name__ == "__main__":
    main()
