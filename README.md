# KML Parsing Utility

A comprehensive web-based application for parsing, visualizing, and managing KML/KMZ files with duplicate detection, geographic data analysis, and interactive mapping capabilities.

## Features

- **KML/KMZ File Upload**: Upload and parse KML/KMZ files from field coordinators
- **Interactive Map Visualization**: View parsed geographic features on an interactive map
- **Duplicate Detection**: Identify overlapping areas between uploaded KML files
- **Analytics Dashboard**: Monitor field activities and coverage across all projects
- **Layer Management**: Toggle different map layers and visualization options
- **Report Generation**: Export comprehensive reports on field coverage

## Tech Stack

- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5, Leaflet.js
- **Backend**: Django, Django REST Framework
- **Database**: SQLite (default)
- **KML Parsing**: fastkml, shapely
- **UI Components**: Bootstrap Icons, Custom CSS

## Prerequisites

- Python 3.8+
- Node.js (for development server, optional)
- Git

## Installation

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd kml-parsing-utility
   ```

2. Set up the backend:

   ```bash
   cd backend
   pip install -r requirements.txt
   python manage.py migrate
   ```

3. The frontend is served as static files and doesn't require additional setup.

## Usage

### Running the Application

1. Start the backend server:

   ```bash
   cd backend
   python manage.py runserver
   ```

   The API server will start on `http://127.0.0.1:8000/`

2. Serve the frontend:

   ```bash
   cd fieldscope-vision
   python -m http.server 3000
   ```

   The frontend will be available at `http://localhost:3000`

3. Access the application in your browser at `http://localhost:3000`

### Uploading KML Files

1. Navigate to the "Upload KML" tab
2. Select a KML or KMZ file using the upload area
3. Fill in the project and region fields
4. Click "Upload & Process"
5. The file will be parsed and visualized on the map

## Project Structure

```
kml-parsing-utility/
├── backend/                 # Django backend application
│   ├── core/               # Core app with models and views
│   │   ├── models.py       # Database models
│   │   ├── views.py        # API endpoints
│   │   ├── parsers.py      # KML parsing logic
│   │   └── serializers.py  # API serializers
│   ├── geokml/             # Django project settings
│   ├── manage.py           # Django management script
│   └── requirements.txt    # Python dependencies
└── fieldscope-vision/      # Frontend application
    ├── index.html          # Main HTML file
    ├── app.js              # Frontend JavaScript
    └── README.md           # Frontend documentation
```

## API Endpoints

- `GET /api/features/` - Get all field areas
- `GET /api/features/geojson/` - Get features as GeoJSON
- `POST /api/uploads/` - Upload and process KML file
- `GET /api/uploads/` - Get all uploads
- `GET /api/duplicates/` - Get duplicate detections
- `GET /api/stats/` - Get dashboard statistics

## Dependencies

### Backend (Python)

- django>=5.0
- djangorestframework
- fastkml
- lxml
- shapely
- corsheaders

### Frontend (CDN)

- Bootstrap 5
- Leaflet.js
- Bootstrap Icons

## Troubleshooting

If you encounter CORS issues, make sure `CORS_ALLOW_ALL_ORIGINS = True` is set in the Django settings.

If KML parsing fails, ensure the file format is valid and supported by the fastkml library.
