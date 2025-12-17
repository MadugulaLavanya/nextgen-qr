import re
import validators
from typing import List, Dict, Any, Tuple
from urllib.parse import urlparse, parse_qs
from models import ContentType, RiskLevel, AnomalyDetail, AnalysisResult
from datetime import datetime
import json

class QRAnalyzer:
    """AI-powered QR/Barcode content analyzer"""
    
    # Suspicious patterns
    SUSPICIOUS_DOMAINS = [
        'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly',
        'is.gd', 'buff.ly', 'adf.ly'
    ]
    
    SUSPICIOUS_TLDS = [
        '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top',
        '.work', '.click', '.link', '.download'
    ]
    
    PHISHING_KEYWORDS = [
        'verify', 'account', 'suspended', 'confirm', 'urgent',
        'security', 'alert', 'update', 'login', 'password',
        'banking', 'paypal', 'amazon', 'apple', 'microsoft'
    ]
    
    def __init__(self):
        self.patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for content classification"""
        return {
            'url': re.compile(r'^https?://[^\s]+', re.IGNORECASE),
            'upi': re.compile(r'^upi://pay\?', re.IGNORECASE),
            'email': re.compile(r'^mailto:|^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'),
            'phone': re.compile(r'^tel:|^\+?[1-9]\d{1,14}$'),
            'sms': re.compile(r'^sms:|^smsto:', re.IGNORECASE),
            'wifi': re.compile(r'^WIFI:', re.IGNORECASE),
            'vcard': re.compile(r'^BEGIN:VCARD', re.IGNORECASE),
            'ean13': re.compile(r'^\d{13}$'),
            'ean8': re.compile(r'^\d{8}$'),
            'upc': re.compile(r'^\d{12}$'),
            'isbn': re.compile(r'^(978|979)\d{10}$'),
        }
    
    def analyze(self, content: str, metadata: Dict[str, Any] = None) -> AnalysisResult:
        """
        Main analysis function
        
        Args:
            content: Decoded QR/barcode content
            metadata: Additional metadata about the scan
            
        Returns:
            AnalysisResult with classification, risk score, and recommendations
        """
        # Step 1: Classify content type
        content_type, category = self._classify_content(content)
        
        # Step 2: Detect anomalies
        anomalies = self._detect_anomalies(content, content_type)
        
        # Step 3: Calculate risk score
        risk_score = self._calculate_risk_score(content, content_type, anomalies)
        risk_level = self._get_risk_level(risk_score)
        
        # Step 4: Generate recommendation
        recommendation = self._generate_recommendation(content_type, risk_level, anomalies)
        
        # Step 5: Extract detailed information
        details = self._extract_details(content, content_type)
        
        return AnalysisResult(
            content_type=content_type,
            category=category,
            risk_score=round(risk_score, 3),
            risk_level=risk_level,
            anomalies=anomalies,
            recommendation=recommendation,
            details=details,
            timestamp=datetime.utcnow()
        )
    
    def _classify_content(self, content: str) -> Tuple[ContentType, str]:
        """Classify content type and category"""
        content = content.strip()
        
        # URL detection
        if self.patterns['url'].match(content):
            parsed = urlparse(content)
            if 'payment' in content.lower() or 'pay' in content.lower():
                return ContentType.URL, "Payment Link"
            elif parsed.netloc:
                return ContentType.URL, f"Website ({parsed.netloc})"
            return ContentType.URL, "Web Link"
        
        # UPI Payment
        if self.patterns['upi'].match(content):
            return ContentType.UPI_PAYMENT, "UPI Payment"
        
        # Email
        if self.patterns['email'].match(content):
            return ContentType.EMAIL, "Email Address"
        
        # Phone
        if self.patterns['phone'].match(content):
            return ContentType.PHONE, "Phone Number"
        
        # SMS
        if self.patterns['sms'].match(content):
            return ContentType.SMS, "SMS Message"
        
        # WiFi
        if self.patterns['wifi'].match(content):
            return ContentType.WIFI, "WiFi Credentials"
        
        # vCard
        if self.patterns['vcard'].match(content):
            return ContentType.VCARD, "Contact Card"
        
        # Product codes
        if self.patterns['ean13'].match(content):
            return ContentType.PRODUCT_CODE, "EAN-13 Barcode"
        if self.patterns['ean8'].match(content):
            return ContentType.PRODUCT_CODE, "EAN-8 Barcode"
        if self.patterns['upc'].match(content):
            return ContentType.PRODUCT_CODE, "UPC Barcode"
        if self.patterns['isbn'].match(content):
            return ContentType.PRODUCT_CODE, "ISBN Book Code"
        
        # Default to plain text
        return ContentType.PLAIN_TEXT, "Plain Text"
    
    def _detect_anomalies(self, content: str, content_type: ContentType) -> List[AnomalyDetail]:
        """Detect potential anomalies and fraud indicators"""
        anomalies = []
        
        if content_type == ContentType.URL:
            anomalies.extend(self._check_url_anomalies(content))
        elif content_type == ContentType.UPI_PAYMENT:
            anomalies.extend(self._check_upi_anomalies(content))
        elif content_type == ContentType.PRODUCT_CODE:
            anomalies.extend(self._check_product_anomalies(content))
        
        # Check for suspicious characters
        if self._has_suspicious_characters(content):
            anomalies.append(AnomalyDetail(
                type="suspicious_characters",
                description="Contains unusual or hidden characters",
                severity="medium"
            ))
        
        return anomalies
    
    def _check_url_anomalies(self, url: str) -> List[AnomalyDetail]:
        """Check URL-specific anomalies"""
        anomalies = []
        parsed = urlparse(url)
        
        # Check for URL shorteners
        if any(domain in parsed.netloc for domain in self.SUSPICIOUS_DOMAINS):
            anomalies.append(AnomalyDetail(
                type="url_shortener",
                description="Uses URL shortening service - destination unknown",
                severity="high"
            ))
        
        # Check for suspicious TLDs
        if any(parsed.netloc.endswith(tld) for tld in self.SUSPICIOUS_TLDS):
            anomalies.append(AnomalyDetail(
                type="suspicious_tld",
                description="Uses suspicious top-level domain",
                severity="high"
            ))
        
        # Check for HTTP (not HTTPS)
        if parsed.scheme == 'http':
            anomalies.append(AnomalyDetail(
                type="insecure_connection",
                description="Uses insecure HTTP connection (not HTTPS)",
                severity="medium"
            ))
        
        # Check for phishing keywords
        url_lower = url.lower()
        found_keywords = [kw for kw in self.PHISHING_KEYWORDS if kw in url_lower]
        if found_keywords:
            anomalies.append(AnomalyDetail(
                type="phishing_indicators",
                description=f"Contains phishing keywords: {', '.join(found_keywords[:3])}",
                severity="critical"
            ))
        
        # Check for IP address instead of domain
        if re.match(r'https?://\d+\.\d+\.\d+\.\d+', url):
            anomalies.append(AnomalyDetail(
                type="ip_address_url",
                description="Uses IP address instead of domain name",
                severity="high"
            ))
        
        # Check for excessive subdomains
        if parsed.netloc.count('.') > 3:
            anomalies.append(AnomalyDetail(
                type="excessive_subdomains",
                description="Unusual number of subdomains",
                severity="medium"
            ))
        
        return anomalies
    
    def _check_upi_anomalies(self, upi: str) -> List[AnomalyDetail]:
        """Check UPI payment anomalies"""
        anomalies = []
        
        try:
            # Parse UPI parameters
            parsed = urlparse(upi)
            params = parse_qs(parsed.query)
            
            # Check for missing required fields
            if 'pa' not in params:
                anomalies.append(AnomalyDetail(
                    type="malformed_upi",
                    description="Missing payee address (pa)",
                    severity="high"
                ))
            
            # Check for unusually high amount
            if 'am' in params:
                try:
                    amount = float(params['am'][0])
                    if amount > 100000:  # 1 lakh
                        anomalies.append(AnomalyDetail(
                            type="high_amount",
                            description=f"Unusually high payment amount: ₹{amount:,.2f}",
                            severity="medium"
                        ))
                except ValueError:
                    anomalies.append(AnomalyDetail(
                        type="invalid_amount",
                        description="Invalid amount format",
                        severity="medium"
                    ))
        except Exception as e:
            anomalies.append(AnomalyDetail(
                type="parsing_error",
                description="Failed to parse UPI data",
                severity="high"
            ))
        
        return anomalies
    
    def _check_product_anomalies(self, code: str) -> List[AnomalyDetail]:
        """Check product code anomalies"""
        anomalies = []
        
        # Validate EAN-13 checksum
        if len(code) == 13 and code.isdigit():
            if not self._validate_ean13_checksum(code):
                anomalies.append(AnomalyDetail(
                    type="invalid_checksum",
                    description="Invalid EAN-13 checksum - may be counterfeit",
                    severity="high"
                ))
        
        # Validate UPC checksum
        if len(code) == 12 and code.isdigit():
            if not self._validate_upc_checksum(code):
                anomalies.append(AnomalyDetail(
                    type="invalid_checksum",
                    description="Invalid UPC checksum - may be counterfeit",
                    severity="high"
                ))
        
        return anomalies
    
    def _validate_ean13_checksum(self, code: str) -> bool:
        """Validate EAN-13 checksum"""
        if len(code) != 13 or not code.isdigit():
            return False
        
        odd_sum = sum(int(code[i]) for i in range(0, 12, 2))
        even_sum = sum(int(code[i]) for i in range(1, 12, 2))
        total = odd_sum + (even_sum * 3)
        checksum = (10 - (total % 10)) % 10
        
        return checksum == int(code[12])
    
    def _validate_upc_checksum(self, code: str) -> bool:
        """Validate UPC checksum"""
        if len(code) != 12 or not code.isdigit():
            return False
        
        odd_sum = sum(int(code[i]) for i in range(0, 11, 2))
        even_sum = sum(int(code[i]) for i in range(1, 11, 2))
        total = (odd_sum * 3) + even_sum
        checksum = (10 - (total % 10)) % 10
        
        return checksum == int(code[11])
    
    def _has_suspicious_characters(self, content: str) -> bool:
        """Check for suspicious or hidden characters"""
        # Check for zero-width characters
        zero_width_chars = ['\u200b', '\u200c', '\u200d', '\ufeff']
        return any(char in content for char in zero_width_chars)
    
    def _calculate_risk_score(self, content: str, content_type: ContentType, 
                             anomalies: List[AnomalyDetail]) -> float:
        """Calculate risk score (0.0 to 1.0)"""
        base_risk = {
            ContentType.URL: 0.3,
            ContentType.UPI_PAYMENT: 0.2,
            ContentType.PRODUCT_CODE: 0.1,
            ContentType.WIFI: 0.15,
            ContentType.EMAIL: 0.1,
            ContentType.PHONE: 0.05,
            ContentType.SMS: 0.1,
            ContentType.VCARD: 0.05,
            ContentType.PLAIN_TEXT: 0.05,
            ContentType.UNKNOWN: 0.4,
        }
        
        risk = base_risk.get(content_type, 0.3)
        
        # Add risk based on anomalies
        severity_weights = {
            'low': 0.05,
            'medium': 0.15,
            'high': 0.25,
            'critical': 0.4
        }
        
        for anomaly in anomalies:
            risk += severity_weights.get(anomaly.severity, 0.1)
        
        # Cap at 1.0
        return min(risk, 1.0)
    
    def _get_risk_level(self, risk_score: float) -> RiskLevel:
        """Convert risk score to risk level"""
        if risk_score < 0.2:
            return RiskLevel.SAFE
        elif risk_score < 0.4:
            return RiskLevel.LOW
        elif risk_score < 0.6:
            return RiskLevel.MEDIUM
        elif risk_score < 0.8:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _generate_recommendation(self, content_type: ContentType, 
                                risk_level: RiskLevel, 
                                anomalies: List[AnomalyDetail]) -> str:
        """Generate user-friendly recommendation"""
        if risk_level == RiskLevel.SAFE:
            recommendations = {
                ContentType.URL: "This appears to be a safe website. You can proceed with confidence.",
                ContentType.UPI_PAYMENT: "This UPI payment request looks legitimate. Verify the amount before proceeding.",
                ContentType.PRODUCT_CODE: "Valid product code. Safe to use for product lookup.",
                ContentType.EMAIL: "Safe email address. You can contact this address.",
                ContentType.PHONE: "Safe phone number. You can call this number.",
                ContentType.VCARD: "Valid contact information. Safe to save to your contacts.",
                ContentType.WIFI: "WiFi credentials detected. Connect only if you trust the source.",
                ContentType.PLAIN_TEXT: "Plain text content. No security concerns detected.",
            }
            return recommendations.get(content_type, "Content appears safe to use.")
        
        elif risk_level == RiskLevel.LOW:
            return "Exercise caution. Verify the source before proceeding."
        
        elif risk_level == RiskLevel.MEDIUM:
            return "⚠️ Moderate risk detected. Carefully verify the source and content before taking action."
        
        elif risk_level == RiskLevel.HIGH:
            if any(a.type == "url_shortener" for a in anomalies):
                return "⚠️ HIGH RISK: URL shortener detected. The actual destination is hidden. Avoid clicking unless you trust the source."
            return "⚠️ HIGH RISK: Multiple security concerns detected. Do not proceed unless you absolutely trust the source."
        
        else:  # CRITICAL
            return "🚨 CRITICAL RISK: Strong phishing or fraud indicators detected. DO NOT PROCEED. This may be a scam attempt."
    
    def _extract_details(self, content: str, content_type: ContentType) -> Dict[str, Any]:
        """Extract detailed information based on content type"""
        details = {"raw_content": content}
        
        if content_type == ContentType.URL:
            parsed = urlparse(content)
            details.update({
                "domain": parsed.netloc,
                "scheme": parsed.scheme,
                "path": parsed.path,
                "has_query": bool(parsed.query)
            })
        
        elif content_type == ContentType.UPI_PAYMENT:
            try:
                parsed = urlparse(content)
                params = parse_qs(parsed.query)
                details.update({
                    "payee": params.get('pa', ['Unknown'])[0],
                    "payee_name": params.get('pn', ['Unknown'])[0],
                    "amount": params.get('am', ['Not specified'])[0],
                    "currency": params.get('cu', ['INR'])[0],
                    "note": params.get('tn', [''])[0]
                })
            except:
                details["error"] = "Failed to parse UPI data"
        
        elif content_type == ContentType.PRODUCT_CODE:
            details.update({
                "code_length": len(content),
                "code_type": self._get_product_code_type(content)
            })
        
        return details
    
    def _get_product_code_type(self, code: str) -> str:
        """Determine product code type"""
        if len(code) == 13:
            return "EAN-13"
        elif len(code) == 8:
            return "EAN-8"
        elif len(code) == 12:
            return "UPC-A"
        elif code.startswith('978') or code.startswith('979'):
            return "ISBN"
        return "Unknown"

# Global analyzer instance
analyzer = QRAnalyzer()
