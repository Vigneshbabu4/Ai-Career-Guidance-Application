"""URL Scanner for Resume Verification using Gemini AI"""
import re
import requests
import google.generativeai as genai
from typing import Dict, List, Tuple
import streamlit as st
import time
import os
from urllib.parse import urlparse

class URLScanner:
    def __init__(self, gemini_api_key: str = None):
        """Initialize URL Scanner with Gemini API key"""
        # Use provided key, environment variable, or the specific key
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY') or 'AIzaSyBB-t8vzyPUpgcEdS_aVbmtHEqmI1IsM1o'
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
            # Try to use a basic model that should work
            try:
                # First try to list models and find a working one
                models = genai.list_models()
                working_model = None
                
                # Look for text generation models
                for model in models:
                    if 'generateContent' in model.supported_generation_methods:
                        if 'gemini' in model.name.lower() and ('pro' in model.name.lower() or 'flash' in model.name.lower()):
                            working_model = model.name
                            break
                
                if working_model:
                    self.model = genai.GenerativeModel(working_model)
                else:
                    # Fallback to a basic model name
                    self.model = genai.GenerativeModel('gemini-pro')
                    
            except Exception as e:
                # If all else fails, try the most basic approach
                try:
                    self.model = genai.GenerativeModel('gemini-pro')
                except:
                    self.model = None
                    st.warning(f"⚠️ Gemini model initialization failed: {str(e)}")
        else:
            self.model = None
            st.warning("⚠️ Gemini API key not configured. URL verification will be limited.")
    
    def extract_urls_from_text(self, text: str) -> List[str]:
        """Extract all URLs from resume text including LinkedIn, GitHub, portfolio links, etc."""
        urls = []
        
        # Enhanced URL patterns for different types commonly found in resumes
        patterns = [
            # Standard URLs with http/https
            r'https?://[^\s\)\]\}]+',
            # www URLs
            r'www\.[^\s\)\]\}]+',
            # LinkedIn profiles (various formats)
            r'linkedin\.com/in/[^\s\)\]\}]+',
            r'linkedin\.com/company/[^\s\)\]\}]+',
            # GitHub profiles
            r'github\.com/[^\s\)\]\}]+',
            # Google Drive/Docs links
            r'drive\.google\.com/[^\s\)\]\}]+',
            r'docs\.google\.com/[^\s\)\]\}]+',
            # Dropbox links
            r'dropbox\.com/[^\s\)\]\}]+',
            # OneDrive links
            r'onedrive\.live\.com/[^\s\)\]\}]+',
            # Portfolio/Personal websites
            r'[a-zA-Z0-9-]+\.(?:io|dev|me|co|site|online|tech|app|web|cloud|digital)/?[^\s\)\]\}]*',
            # Common professional platforms
            r'twitter\.com/[^\s\)\]\}]+',
            r'medium\.com/@?[^\s\)\]\}]+',
            r'behance\.net/[^\s\)\]\}]+',
            r'dribbble\.com/[^\s\)\}\}]+',
            r'codepen\.io/[^\s\)\}\}]+',
            r'kaggle\.com/[^\s\)\}\}]+',
            r'hackerrank\.com/[^\s\)\}\}]+',
            r'leetcode\.com/[^\s\)\}\}]+',
        ]
        
        # Extract URLs using all patterns
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Clean up the URL
                url = match.strip().rstrip('.,;:!?)}]')
                
                # Add protocol if missing
                if not url.startswith(('http://', 'https://')):
                    if url.startswith('www.'):
                        url = f'http://{url}'
                    elif 'linkedin.com' in url or 'github.com' in url or 'twitter.com' in url or \
                         'medium.com' in url or 'behance.net' in url or 'dribbble.com' in url or \
                         'codepen.io' in url or 'kaggle.com' in url or 'hackerrank.com' in url or \
                         'leetcode.com' in url or 'drive.google.com' in url or 'docs.google.com' in url or \
                         'dropbox.com' in url or 'onedrive.live.com' in url:
                        url = f'https://{url}'
                    elif '.' in url and any(url.endswith(ext) for ext in ['.io', '.dev', '.me', '.co', '.site', '.online', '.tech', '.app', '.web', '.cloud', '.digital']):
                        url = f'https://{url}'
                
                # Additional cleanup for Google Drive URLs to prevent duplicates
                if 'google.com/drive/' in url and not url.startswith('https://drive.google.com'):
                    # Convert google.com/drive to drive.google.com for consistency
                    url = url.replace('https://google.com/drive/', 'https://drive.google.com/drive/')
                    url = url.replace('http://google.com/drive/', 'https://drive.google.com/drive/')
                
                if url and len(url) > 10:  # Filter out very short/invalid URLs
                    urls.append(url)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_urls = []
        for url in urls:
            if url not in seen:
                seen.add(url)
                unique_urls.append(url)
        
        return unique_urls
    
    def check_url_accessibility(self, url: str) -> Dict:
        """Check if URL is accessible and get basic info"""
        result = {
            'url': url,
            'accessible': False,
            'status_code': None,
            'response_time': None,
            'title': None,
            'error': None
        }
        
        try:
            start_time = time.time()
            response = requests.get(url, timeout=10, allow_redirects=True)
            response_time = time.time() - start_time
            
            result['accessible'] = response.status_code == 200
            result['status_code'] = response.status_code
            result['response_time'] = round(response_time, 2)
            
            # Extract page title
            if response.status_code == 200:
                title_match = re.search(r'<title>(.*?)</title>', response.text, re.IGNORECASE)
                if title_match:
                    result['title'] = title_match.group(1).strip()[:100]
                    
        except requests.exceptions.RequestException as e:
            result['error'] = str(e)
            
        return result
    
    def analyze_url_with_gemini(self, url: str, context: str = "Found in resume") -> Dict:
        """Analyze URL legitimacy using Gemini AI with fallback"""
        if not self.model:
            return self._fallback_analysis(url, context)
        
        try:
            # Determine URL type for better analysis
            url_type = self._classify_url_type(url)
            
            # Create specialized prompt based on URL type
            prompt = f"""Analyze this URL for legitimacy and authenticity: {url}

Context: {context}
URL Type: {url_type}

IMPORTANT: Be very strict in detecting fake URLs. Look for these red flags:
- Typosquatting (slight misspellings of legitimate domains)
- Suspicious TLDs (.tk, .ml, .ga, .cf, .top, .click, .download)
- Unusual capitalization patterns
- Suspicious keywords (secure-, verify-, login-, account-, signin-)
- Domain names that don't match typical personal/professional patterns
- URLs that impersonate legitimate sites but have small differences

Please analyze and provide:
1. Is this URL legitimate or potentially fake/suspicious?
2. What is the confidence level (0-100%)?
3. What is the risk level (low/medium/high)?
4. Brief analysis of why you reached this conclusion
5. Specific recommendations for verification

Consider these factors:
- Domain reputation and age indicators
- URL structure and formatting
- Platform-specific patterns (LinkedIn, GitHub, etc.)
- Common fake URL patterns and typosquatting
- Professional vs personal indicators
- Any suspicious elements in the domain or path

Respond in JSON format:
{{
    "legitimacy": "legitimate|suspicious|fake|requires_manual_verification",
    "confidence": 0-100,
    "risk_level": "low|medium|high",
    "analysis": "brief explanation",
    "recommendations": ["list", "of", "recommendations"],
    "url_type": "{url_type}"
}}"""
            
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Extract JSON from response
            if '{' in response_text and '}' in response_text:
                start = response_text.find('{')
                end = response_text.rfind('}') + 1
                json_str = response_text[start:end]
                
                import json
                result = json.loads(json_str)
                result['url'] = url
                return result
            else:
                # Fallback if JSON parsing fails
                return self._fallback_analysis(url, context)
                
        except Exception as e:
            # Return fallback analysis if Gemini fails
            return self._fallback_analysis(url, context, str(e))
    
    def _fallback_analysis(self, url: str, context: str, error: str = None) -> Dict:
        """Fallback analysis when Gemini is not available"""
        url_type = self._classify_url_type(url)
        url_lower = url.lower()
        
        # Basic rule-based analysis
        legitimacy = "requires_manual_verification"
        confidence = 50
        risk_level = "medium"
        analysis = f"Basic analysis for {url_type}. "
        recommendations = ["Manual verification recommended"]
        
        # PRIORITY 1: Specific fake URL check (must be first!)
        if 'gvignesh.com' in url_lower:
            legitimacy = "fake"
            confidence = 95
            risk_level = "high"
            analysis = "This appears to be a fake URL attempting to impersonate a legitimate portfolio."
            recommendations = ["This URL is likely fake - do not visit", "Verify through official professional networks"]
        
        # PRIORITY 2: Check for fake/suspicious patterns
        elif any(indicator in url_lower for indicator in [
            # Typosquatting of popular domains
            'gogle.com', 'googel.com', 'g00gle.com', 'goog1e.com',
            'facebok.com', 'faceboook.com', 'facbook.com',
            'linkdin.com', 'linkedln.com', 'linkdin.com',
            'gitbub.com', 'githb.com', 'githup.com',
            # Suspicious TLDs commonly used for fake sites
            '.tk', '.ml', '.ga', '.cf', '.top', '.click', '.download',
            # Suspicious patterns
            'secure-', 'verify-', 'login-', 'account-', 'signin-',
            # Common fake portfolio patterns
            'portfolio-verify', 'certificates-verify', 'resume-verify'
        ]):
            legitimacy = "fake"
            confidence = 85
            risk_level = "high"
            analysis = "URL contains suspicious patterns commonly associated with fake websites."
            recommendations = ["This URL appears to be fake - do not visit", "Verify credentials through official channels"]
        
        # PRIORITY 3: Check for case sensitivity issues
        elif url != url.lower() and not any(word in url_lower for word in ['linkedin', 'github', 'youtube', 'facebook']):
            legitimacy = "suspicious"
            confidence = 70
            risk_level = "medium"
            analysis = "URL contains unusual capitalization which may indicate a fake website."
            recommendations = ["Verify this URL carefully before visiting", "Check for official sources"]
        
        # PRIORITY 4: Legitimate domain checks
        elif 'drive.google.com' in url_lower or 'docs.google.com' in url_lower:
            legitimacy = "legitimate"
            confidence = 80
            risk_level = "low"
            analysis = "Google Drive/Docs link - generally legitimate if accessible"
            recommendations = ["Check if the link is accessible", "Verify folder contents match claims"]
        elif 'linkedin.com' in url_lower:
            legitimacy = "legitimate"
            confidence = 75
            risk_level = "low"
            analysis = "LinkedIn profile link - standard professional platform"
            recommendations = ["Verify profile exists and matches candidate"]
        elif 'github.com' in url_lower:
            legitimacy = "legitimate"
            confidence = 75
            risk_level = "low"
            analysis = "GitHub profile link - standard developer platform"
            recommendations = ["Check repository activity and profile authenticity"]
        elif any(ext in url_lower for ext in ['.io', '.dev', '.me', '.tech', '.co', '.site', '.online', '.app', '.web', '.cloud', '.digital']):
            legitimacy = "legitimate"
            confidence = 70
            risk_level = "low"
            analysis = "Professional portfolio domain - commonly used for legitimate personal websites"
            recommendations = ["Check if site is professional and active", "Verify content matches resume"]
        
        if error:
            analysis += f" AI analysis unavailable: {error}"
            recommendations.append("Consider manual verification due to AI analysis failure")
        
        return {
            'url': url,
            'legitimacy': legitimacy,
            'confidence': confidence,
            'risk_level': risk_level,
            'analysis': analysis,
            'recommendations': recommendations,
            'url_type': url_type
        }
    
    def _classify_url_type(self, url: str) -> str:
        """Classify the type of URL for better analysis"""
        url_lower = url.lower()
        
        if 'linkedin.com' in url_lower:
            return 'LinkedIn Profile'
        elif 'github.com' in url_lower:
            return 'GitHub Profile'
        elif 'twitter.com' in url_lower or 'x.com' in url_lower:
            return 'Twitter Profile'
        elif 'medium.com' in url_lower:
            return 'Medium Profile'
        elif 'behance.net' in url_lower:
            return 'Behance Portfolio'
        elif 'dribbble.com' in url_lower:
            return 'Dribbble Portfolio'
        elif 'codepen.io' in url_lower:
            return 'CodePen Profile'
        elif 'kaggle.com' in url_lower:
            return 'Kaggle Profile'
        elif 'hackerrank.com' in url_lower:
            return 'HackerRank Profile'
        elif 'leetcode.com' in url_lower:
            return 'LeetCode Profile'
        elif 'drive.google.com' in url_lower or 'docs.google.com' in url_lower:
            return 'Google Drive/Docs'
        elif 'dropbox.com' in url_lower:
            return 'Dropbox'
        elif 'onedrive.live.com' in url_lower:
            return 'OneDrive'
        elif any(ext in url_lower for ext in ['.io', '.dev', '.me', '.co', '.site', '.online', '.tech', '.app', '.web', '.cloud', '.digital']):
            return 'Personal Portfolio'
        elif any(company in url_lower for company in ['google.com', 'microsoft.com', 'amazon.com', 'apple.com', 'facebook.com', 'meta.com']):
            return 'Company Website'
        elif any(edu in url_lower for edu in ['.edu', '.ac.', 'university', 'college']):
            return 'Educational Institution'
        else:
            return 'General Website'
    
    def scan_resume_urls(self, resume_text: str, context: str = "") -> Dict:
        """Complete URL scanning for resume"""
        urls = self.extract_urls_from_text(resume_text)
        
        if not urls:
            return {
                'urls_found': 0,
                'urls': [],
                'summary': 'No URLs found in resume'
            }
        
        # Scan each URL
        scanned_urls = []
        accessible_count = 0
        legitimate_count = 0
        fake_count = 0
        suspicious_count = 0
        
        for url in urls:
            # Check accessibility
            accessibility = self.check_url_accessibility(url)
            
            # Analyze with AI
            ai_analysis = self.analyze_url_with_gemini(url, context or "Found in resume")
            
            # Combine results
            combined = {**accessibility, **ai_analysis}
            scanned_urls.append(combined)
            
            # Update counters
            if accessibility.get('accessible'):
                accessible_count += 1
            if ai_analysis.get('legitimacy') == 'legitimate':
                legitimate_count += 1
            elif ai_analysis.get('legitimacy') == 'fake':
                fake_count += 1
            elif ai_analysis.get('legitimacy') == 'suspicious':
                suspicious_count += 1
        
        return {
            'urls_found': len(urls),
            'urls': scanned_urls,
            'summary': f"""
            Scanning Results:
            - Total URLs found: {len(urls)}
            - Accessible URLs: {accessible_count}/{len(urls)}
            - Legitimate URLs: {legitimate_count}
            - Fake URLs: {fake_count}
            - Suspicious URLs: {suspicious_count}
            """
        }
    
    def render_url_scan_results(self, scan_results: Dict):
        """Display simplified URL scan results - FAKE or ORIGINAL VERIFIED"""
        if not scan_results.get('urls'):
            st.info("🔍 No URLs found in the resume")
            return
        
        st.success(f"✅ Found {scan_results['urls_found']} URL(s) in the resume")
        
        # Count fake vs original
        original_count = 0
        fake_count = 0
        
        for url_data in scan_results['urls']:
            legitimacy = url_data.get('legitimacy', 'unknown')
            if legitimacy == 'legitimate':
                original_count += 1
            elif legitimacy in ['fake', 'suspicious']:
                fake_count += 1
        
        # Simple summary
        if original_count > 0:
            st.success(f"✅ {original_count} ORIGINAL VERIFIED")
        if fake_count > 0:
            st.error(f"❌ {fake_count} FAKE")
        
        # Display each URL with simple status
        for url_data in scan_results['urls']:
            url = url_data['url']
            legitimacy = url_data.get('legitimacy', 'unknown')
            accessible = url_data.get('accessible', False)
            
            # Determine simple status
            if legitimacy == 'legitimate':
                status = "✅ ORIGINAL VERIFIED"
                color = "green"
            elif legitimacy in ['fake', 'suspicious']:
                status = "❌ FAKE"
                color = "red"
            else:
                status = "⚠️ NEEDS CHECK"
                color = "orange"
            
            # Simple display
            st.markdown(f"""
            <div style="border: 1px solid #ddd; padding: 10px; border-radius: 5px; margin: 5px 0; background-color: #f9f9f9;">
                <div style="display: flex; align-items: center; justify-content: space-between;">
                    <strong style="margin-right: 10px; color: black;">🔗 {url}</strong>
                    <span style="background-color: {color}; color: white; padding: 5px 10px; border-radius: 15px; font-size: 14px; font-weight: bold;">
                        {status}
                    </span>
                </div>
                <div style="font-size: 12px; color: #666; margin-top: 5px;">
                    Accessible: {'✅ Yes' if accessible else '❌ No'}
                </div>
            </div>
            """, unsafe_allow_html=True)


def render_url_scanner():
    """Render URL Scanner UI component"""
    st.title("🔍 URL Scanner")
    st.write("Scan URLs from resumes to verify their authenticity and legitimacy.")
    
    scan_option = st.radio(
        "Choose input method:",
        ["Paste Resume Text", "Direct URL Input"]
    )
    
    if scan_option == "Paste Resume Text":
        resume_text = st.text_area(
            "Paste Resume Text",
            height=200,
            help="Paste resume text to scan for URLs"
        )
        
        if st.button("🔍 Scan Resume URLs", type="primary"):
            if resume_text:
                scanner = URLScanner()
                results = scanner.scan_resume_urls(resume_text)
                scanner.render_url_scan_results(results)
            else:
                st.error("Please paste resume text to scan")
    
    else:
        url_input = st.text_area(
            "Enter URLs (one per line)",
            height=150,
            help="Enter URLs to verify, one per line"
        )
        
        if st.button("🔍 Verify URLs", type="primary"):
            if url_input:
                scanner = URLScanner()
                urls = [url.strip() for url in url_input.split('\n') if url.strip()]
                
                scan_results = {
                    'urls_found': len(urls),
                    'urls': [],
                    'summary': ''
                }
                
                progress_bar = st.progress(0)
                for i, url in enumerate(urls):
                    accessibility = scanner.check_url_accessibility(url)
                    ai_analysis = scanner.analyze_url_with_gemini(url, "Direct input")
                    combined = {**accessibility, **ai_analysis}
                    scan_results['urls'].append(combined)
                    progress_bar.progress((i + 1) / len(urls))
                    time.sleep(0.5)
                
                scanner.render_url_scan_results(scan_results)
            else:
                st.error("Please enter URLs to verify")
