# Skill Bartering System

A modern web-based platform built with Streamlit that enables students to exchange skills with one another. Learn from your peers, teach your expertise, and grow together!

## Features

- **User Authentication**: Secure login and registration system with institutional email verification
- **Skill Management**: Add, showcase, and manage your skills with categories and proficiency levels
- **Skill Discovery**: Browse and search for skills offered by other users
- **Skill Exchanges**: Propose and manage skill exchange requests
- **Real-time Messaging**: Chat with exchange partners with file attachment support
- **Analytics Dashboard**: Visualize your skill-sharing journey with charts and statistics
- **User Profiles**: Customizable profiles with profile pictures and social links
- **Rating System**: Rate and be rated on completed exchanges
- **Achievement Badges**: Earn badges based on your community participation

## Tech Stack

- **Frontend**: Streamlit (Python web framework)
- **Backend**: Python
- **Database**: SQLite
- **Data Visualization**: Plotly
- **Image Processing**: Pillow (PIL)

## Project Structure

```
Skill_Bartering_System/
├── app.py                    # Main Streamlit application
├── setup.py                  # Setup configuration
├── setup_database.py         # Database initialization
├── requirements.txt          # Project dependencies
├── auth/
│   └── authentication.py     # Authentication logic
├── database/
│   ├── __init__.py
│   ├── db_manager.py         # Database manager
│   └── migrations.py         # Database migrations
├── config/
│   └── config.py             # Configuration settings
├── utils/
│   ├── __init__.py
│   ├── helpers.py            # Helper functions
│   ├── validators.py         # Input validation
│   ├── ui_components.py      # UI component utilities
│   └── advanced_features.py  # Advanced features
├── assets/
│   └── style.css             # Custom CSS styles
└── .streamlit/
    └── config.toml           # Streamlit configuration
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/Skill_Bartering_System.git
   cd Skill_Bartering_System
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   # or
   source .venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python setup_database.py
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

The application will open in your default browser at `http://localhost:8501`

## Usage

### For Users

1. **Create an Account**
   - Register with your institutional email (@geu.ac.in or @gehu.ac.in)
   - Set a strong password

2. **Add Your Skills**
   - Navigate to "My Skills" tab
   - Click "Add Skill" and fill in details
   - Specify category, proficiency level, and description

3. **Browse Available Skills**
   - Use the "Browse Skills" tab to find skills offered by others
   - Search by keyword or filter by category
   - View user profiles before initiating exchanges

4. **Propose an Exchange**
   - Click on a skill card to view the user's profile
   - Initiate an exchange request

5. **Manage Your Exchanges**
   - Accept or reject pending exchange requests
   - Chat with your exchange partner
   - Upload files during conversations
   - Mark exchanges as completed

6. **Track Your Progress**
   - View analytics dashboard
   - Check your achievement badges
   - See ratings received from other users

## Database

The application uses SQLite for data persistence. Key tables include:

- **users**: User account information
- **skills**: User skills and expertise
- **exchanges**: Skill exchange requests and status
- **messages**: Communication between exchange partners
- **ratings**: User ratings and feedback

## Key Functions

### Authentication (`auth/authentication.py`)
- User registration and login
- Password hashing and verification
- Email validation

### Database Management (`database/db_manager.py`)
- Database initialization
- CRUD operations for all entities
- Query building and execution

### Helpers (`utils/helpers.py`)
- Skill operations (create, retrieve, update, delete)
- Exchange management
- Messaging functions
- Analytics calculations

### Validators (`utils/validators.py`)
- Email format validation
- Password strength validation
- Skill input validation

## Features in Detail

### Skill Bartering
- Propose skill exchanges with other users
- Accept or reject incoming exchange proposals
- Track exchange status (Pending, Accepted, Completed, Rejected)

### Messaging System
- Real-time chat with exchange partners
- File attachment support (images, videos, documents)
- Message read status tracking

### Analytics & Insights
- Skills distribution by category (Pie chart)
- Exchange status breakdown (Bar chart)
- Ratings received (Star ratings)
- Community points and achievement badges

### Profile Management
- Upload and manage profile picture
- Edit bio and social links
- View personal statistics

## Configuration

### Streamlit Configuration (`.streamlit/config.toml`)
- Page layout settings
- Sidebar state
- Theme customization

### Application Configuration (`config/config.py`)
- Email domain whitelist
- Database settings
- Feature flags

## Security Features

- Password hashing using secure algorithms
- Email verification for institutional accounts only
- Session management for user authentication
- Input validation and sanitization

## Performance Considerations

- Database indexing on frequently queried fields
- Lazy loading of user profiles
- Image compression for profile pictures
- Efficient query building to minimize database calls

## Contributing

We welcome contributions! Please feel free to submit pull requests or open issues for bugs and feature requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues, questions, or suggestions, please open an issue on GitHub or contact the development team.

## Authors

- Development Team - Skill Bartering System Contributors

## Acknowledgments

- Built with Streamlit for rapid web application development
- Plotly for beautiful data visualizations
- Inspired by peer-to-peer learning communities
