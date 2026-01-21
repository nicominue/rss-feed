import requests
from bs4 import BeautifulSoup
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom
import json
import os

class FacebookRSSGenerator:
    def __init__(self, page_username):
        self.page_username = page_username
        self.page_url = f"https://www.facebook.com/{page_username}"
        self.output_file = "feed.xml"
        
    def fetch_via_rss_bridge(self):
        """
        Usa RSS Bridge API para obtener posts
        """
        try:
            # RSS Bridge público
            bridge_url = f"https://rss-bridge.org/bridge01/?action=display&bridge=Facebook&context=User&u={self.page_username}&format=Json"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (compatible; RSS Feed Generator/1.0)'
            }
            
            response = requests.get(bridge_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            posts = response.json()
            print(f"✅ Se obtuvieron {len(posts)} posts")
            return posts
            
        except Exception as e:
            print(f"❌ Error al obtener posts: {e}")
            return []
    
    def create_rss_feed(self, posts):
        """
        Crea el archivo RSS
        """
        rss = Element('rss', version='2.0')
        rss.set('xmlns:atom', 'http://www.w3.org/2005/Atom')
        channel = SubElement(rss, 'channel')
        
        # Info del canal
        SubElement(channel, 'title').text = f"EDELAR - Facebook Feed"
        SubElement(channel, 'link').text = self.page_url
        SubElement(channel, 'description').text = f"Feed RSS de {self.page_username}"
        SubElement(channel, 'language').text = "es"
        SubElement(channel, 'lastBuildDate').text = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # Self link
        atom_link = SubElement(channel, '{http://www.w3.org/2005/Atom}link')
        atom_link.set('href', 'https://TU-USUARIO.github.io/edelar-rss-feed/feed.xml')
        atom_link.set('rel', 'self')
        atom_link.set('type', 'application/rss+xml')
        
        # Agregar posts
        for post in posts:
            item = SubElement(channel, 'item')
            
            title = post.get('title', 'Sin título')[:200]
            SubElement(item, 'title').text = title
            
            link = post.get('uri', self.page_url)
            SubElement(item, 'link').text = link
            SubElement(item, 'guid', isPermaLink='false').text = link
            
            content = post.get('content', '')
            if content:
                SubElement(item, 'description').text = f"<![CDATA[{content}]]>"
            
            # Fecha
            timestamp = post.get('timestamp')
            if timestamp:
                try:
                    date = datetime.fromtimestamp(int(timestamp))
                    SubElement(item, 'pubDate').text = date.strftime('%a, %d %b %Y %H:%M:%S GMT')
                except:
                    pass
        
        # Convertir a XML
        xml_string = minidom.parseString(tostring(rss, encoding='utf-8')).toprettyxml(indent="  ", encoding='utf-8')
        
        with open(self.output_file, 'wb') as f:
            f.write(xml_string)
        
        print(f"✅ RSS generado: {self.output_file}")
    
    def generate(self):
        """
        Proceso completo
        """
        print(f"🔄 Generando RSS para {self.page_username}...")
        posts = self.fetch_via_rss_bridge()
        
        if posts:
            self.create_rss_feed(posts)
        else:
            print("⚠️ No se pudieron obtener posts, manteniendo feed anterior")

if __name__ == "__main__":
    generator = FacebookRSSGenerator("edelarsalr")
    generator.generate()
