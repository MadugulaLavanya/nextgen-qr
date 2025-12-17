# NextGen QR Code Analysis System

An intelligent barcode and QR code analysis assistant powered by AI. Provides real-time content classification, anomaly detection, risk assessment, and actionable recommendations.

## Features

### 🎯 Core Capabilities
- **AI-Powered Analysis**: Intelligent classification of QR/barcode content
- **Real-time Camera Scanning**: Live QR code detection using device camera
- **Image Upload**: Scan QR codes from uploaded images
- **Risk Assessment**: 0-1 risk scoring with visual indicators
- **Anomaly Detection**: Identifies phishing, fraud, and suspicious patterns
- **Smart Recommendations**: Context-aware suggestions based on risk level

### 🔍 Content Type Detection
- URLs (with phishing detection)
- UPI Payment QR codes
- Product barcodes (EAN-13, EAN-8, UPC, ISBN)
- Contact cards (vCard)
- WiFi credentials
- Email addresses
- Phone numbers
- SMS messages
- Plain text

### 🛡️ Security Features
- URL shortener detection
- Suspicious TLD identification
- Phishing keyword detection
- Invalid checksum detection (for product codes)
- Malformed data identification
- Hidden character detection

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **pyzbar**: Barcode/QR code decoding
- **OpenCV**: Image processing
- **SQLite**: Lightweight database

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with glassmorphism
- **Vanilla JavaScript**: No framework dependencies
- **jsQR**: Client-side QR detection
- **MediaDevices API**: Camera access

## Installation

### Prerequisites
- Python 3.8+
- pip
- Modern web browser with camera support

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
```

3. Activate virtual environment:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Start the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Open `index.html` in a web browser, or serve with a local server:
```bash
# Python
python -m http.server 3000

# Node.js
npx serve -p 3000
```

3. Access the application at `http://localhost:3000`

## API Documentation

### Endpoints

#### POST `/api/analyze`
Analyze decoded QR/barcode content

**Request:**
```json
{
  "content": "https://example.com",
  "metadata": {}
}
```

**Response:**
```json
{
  "content_type": "url",
  "category": "Website (example.com)",
  "risk_score": 0.3,
  "risk_level": "low",
  "anomalies": [],
  "recommendation": "This appears to be a safe website...",
  "details": {
    "raw_content": "https://example.com",
    "domain": "example.com",
    "scheme": "https"
  },
  "timestamp": "2025-12-17T12:00:00"
}
```

#### POST `/api/scan`
Decode and analyze QR/barcode from image

**Request:**
```json
{
  "image_data": "data:image/png;base64,..."
}
```

#### GET `/api/history`
Retrieve scan history

**Query Parameters:**
- `limit`: Maximum records (default: 50)
- `risk_level`: Filter by risk level

#### GET `/api/stats`
Get analytics and statistics

**Query Parameters:**
- `days`: Number of days to include (default: 30)

## Usage Examples

### Camera Scanning
1. Click "Start Camera" button
2. Point camera at QR code
3. Wait for automatic detection
4. View analysis results

### Image Upload
1. Switch to "Upload" tab
2. Click upload area or drag image
3. Select image file
4. View analysis results

### Risk Levels

| Risk Score | Level | Color | Description |
|------------|-------|-------|-------------|
| 0.0 - 0.2 | Safe | Green | No concerns detected |
| 0.2 - 0.4 | Low | Blue | Minor caution advised |
| 0.4 - 0.6 | Medium | Yellow | Verify before proceeding |
| 0.6 - 0.8 | High | Orange | Multiple concerns detected |
| 0.8 - 1.0 | Critical | Red | Strong fraud indicators |

## Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
DATABASE_URL=sqlite:///./qr_analysis.db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=*
```

### Frontend Configuration

Edit `app.js` to change API endpoint:

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

## Development

### Running Tests
```bash
cd backend
pytest tests/ -v
```

### Code Structure

```
nextgen qr/
├── backend/
│   ├── main.py           # FastAPI app entry point
│   ├── models.py         # Pydantic & SQLAlchemy models
│   ├── database.py       # Database configuration
│   ├── analyzer.py       # AI analysis engine
│   ├── decoder.py        # Barcode/QR decoder
│   ├── routes.py         # API endpoints
│   └── requirements.txt  # Python dependencies
├── frontend/
│   ├── index.html        # Main HTML page
│   ├── styles.css        # Styling
│   └── app.js            # Application logic
└── README.md
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Opera 76+

**Note:** Camera scanning requires HTTPS in production (except localhost)

## Security Considerations

- API uses CORS protection (configure for production)
- Input validation on all endpoints
- SQL injection protection via ORM
- XSS protection in frontend
- Rate limiting recommended for production

## Future Enhancements

- [ ] Multi-language support
- [ ] Batch scanning
- [ ] Export reports (PDF/CSV)
- [ ] Advanced analytics dashboard
- [ ] Machine learning model integration
- [ ] Real-time threat database updates
- [ ] User authentication
- [ ] API key management

## License

MIT License - feel free to use for personal or commercial projects

## Support

For issues or questions:
1. Check existing documentation
2. Review API error messages
3. Enable debug logging
4. Check browser console for errors

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

**Built with ❤️ using FastAPI and modern web technologies**
