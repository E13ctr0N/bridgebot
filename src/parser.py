"""
TOR bridge parser module.
Fetches and parses obfs4 bridges from bridges.torproject.org.
"""

import asyncio
import logging
from typing import List, Set, Optional
import httpx
from bs4 import BeautifulSoup
import re

logger = logging.getLogger(__name__)


class TorBridgeParser:
    """Parser for TOR bridges from bridges.torproject.org."""
    
    def __init__(self, request_delay: int = 60):
        """Initialize the parser with rate limiting."""
        self.request_delay = request_delay
        self.base_url = "https://bridges.torproject.org/bridges"
        self.obfs4_url = f"{self.base_url}?transport=obfs4"
        
    async def fetch_bridges_page(self) -> Optional[str]:
        """Fetch the bridges page content."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
                logger.info("Fetching bridges page...")
                response = await client.get(self.obfs4_url)
                response.raise_for_status()
                
                logger.info(f"Successfully fetched page: {response.status_code}")
                logger.debug(f"Response length: {len(response.text)} characters")
                return response.text
                
        except httpx.TimeoutException:
            logger.error("Request timeout while fetching bridges")
            return None
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error while fetching bridges: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error while fetching bridges: {e}")
            return None
    
    def parse_bridges(self, html_content: str) -> List[str]:
        """Parse bridges from HTML content."""
        if not html_content:
            return []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            bridges = []
            
            logger.debug(f"HTML content length: {len(html_content)}")
            
            # Method 1: Look for bridge lines in <pre> tags
            pre_tags = soup.find_all('pre')
            for pre in pre_tags:
                text = pre.get_text(strip=True)
                bridge_lines = self._extract_obfs4_bridges(text)
                bridges.extend(bridge_lines)
                if bridge_lines:
                    logger.debug(f"Found {len(bridge_lines)} bridges in <pre> tag")
            
            # Method 2: Look for bridge lines in <code> tags
            code_tags = soup.find_all('code')
            for code in code_tags:
                text = code.get_text(strip=True)
                bridge_lines = self._extract_obfs4_bridges(text)
                bridges.extend(bridge_lines)
                if bridge_lines:
                    logger.debug(f"Found {len(bridge_lines)} bridges in <code> tag")
            
            # Method 3: Look for bridge lines in divs with specific classes
            bridge_containers = soup.find_all(['div', 'span'], class_=re.compile(r'bridge|tor|obfs', re.I))
            for container in bridge_containers:
                text = container.get_text(strip=True)
                bridge_lines = self._extract_obfs4_bridges(text)
                bridges.extend(bridge_lines)
                if bridge_lines:
                    logger.debug(f"Found {len(bridge_lines)} bridges in container with class: {container.get('class')}")
            
            # Method 4: Search in the entire page text
            page_text = soup.get_text()
            bridge_lines = self._extract_obfs4_bridges(page_text)
            bridges.extend(bridge_lines)
            if bridge_lines:
                logger.debug(f"Found {len(bridge_lines)} bridges in page text")
            
            # Method 5: Look for specific patterns in raw HTML
            raw_bridges = self._extract_obfs4_bridges(html_content)
            bridges.extend(raw_bridges)
            if raw_bridges:
                logger.debug(f"Found {len(raw_bridges)} bridges in raw HTML")
            
            # Remove duplicates while preserving order
            seen = set()
            unique_bridges = []
            for bridge in bridges:
                # Clean the bridge line before checking
                clean_bridge = bridge.strip()
                if clean_bridge not in seen and self.validate_bridge(clean_bridge):
                    seen.add(clean_bridge)
                    unique_bridges.append(clean_bridge)
            
            logger.info(f"Parsed {len(unique_bridges)} unique valid bridges")
            return unique_bridges
            
        except Exception as e:
            logger.error(f"Error parsing bridges: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return []
    
    def _extract_obfs4_bridges(self, text: str) -> List[str]:
        """Extract obfs4 bridge lines from text."""
        bridges = []
        
        # Updated pattern for obfs4 bridges based on actual format
        # Format: obfs4 <IP>:<PORT> <FINGERPRINT> cert=<CERT> iat-mode=<MODE>
        obfs4_pattern = r'obfs4\s+\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d+\s+[A-F0-9]{40}\s+cert=[A-Za-z0-9+/=]+\s+iat-mode=\d+'
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            # Clean HTML tags
            line = re.sub(r'<[^>]+>', '', line)
            if re.search(obfs4_pattern, line):
                bridges.append(line)
                logger.debug(f"Found bridge: {hash(line) % 10000}...")
        
        # Also try a more flexible pattern
        if not bridges:
            flexible_pattern = r'obfs4\s+\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d+\s+[A-F0-9]{40}\s+cert=[A-Za-z0-9+/=]+'
            for line in lines:
                line = line.strip()
                # Clean HTML tags
                line = re.sub(r'<[^>]+>', '', line)
                if re.search(flexible_pattern, line):
                    bridges.append(line)
                    logger.debug(f"Found bridge (flexible): {hash(line) % 10000}...")
        
        return bridges
    
    async def get_bridges(self) -> List[str]:
        """Main method to fetch and parse bridges."""
        logger.info("Starting bridge parsing...")
        
        # Fetch the page
        html_content = await self.fetch_bridges_page()
        if not html_content:
            logger.warning("No content received from bridges page")
            return []
        
        # Parse bridges
        bridges = self.parse_bridges(html_content)
        
        if not bridges:
            logger.warning("No bridges found on the page")
        else:
            logger.info(f"Successfully parsed {len(bridges)} bridges")
        
        return bridges
    
    def validate_bridge(self, bridge_line: str) -> bool:
        """Validate if a bridge line is properly formatted."""
        if not bridge_line or not bridge_line.strip():
            return False
        
        line = bridge_line.strip()
        
        # Check if it starts with obfs4
        if not line.startswith('obfs4 '):
            return False
        
        # Check for required components
        if 'cert=' not in line or 'iat-mode=' not in line:
            return False
        
        # Basic validation for obfs4 bridges
        parts = line.split()
        if len(parts) < 4:  # obfs4, IP:PORT, FINGERPRINT, cert=..., iat-mode=...
            return False
        
        if not parts[0] == 'obfs4':
            return False
        
        # Check IP:PORT format
        try:
            ip_port = parts[1]
            if ':' not in ip_port:
                return False
            ip, port = ip_port.split(':')
            # Basic IP validation
            ip_parts = ip.split('.')
            if len(ip_parts) != 4:
                return False
            for part in ip_parts:
                if not 0 <= int(part) <= 255:
                    return False
            # Basic port validation
            if not 1 <= int(port) <= 65535:
                return False
        except (ValueError, IndexError):
            return False
        
        return True
