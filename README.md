# Portfolio Web Application

A modern, responsive portfolio website built with Flask that showcases projects, skills, and provides a contact form with email functionality. The application includes an admin panel for easy content management.

## Features

### 🌟 Main Features
- **Responsive Design**: Mobile-first approach with modern UI/UX using TailwindCSS
- **Project Showcase**: Display portfolio projects with images, descriptions, and GitHub links
- **Skills Section**: Highlight technical skills with proficiency levels
- **Contact Form**: Functional contact form with email notifications and reCAPTCHA protection
- **Social Links**: Connect through various social media platforms
- **Admin Panel**: Secure content management system with authentication

### 🔐 Security Features
- **Admin Authentication**: Password-protected admin area with session management
- **reCAPTCHA Integration**: Protect against spam submissions
- **Input Validation**: Form validation and sanitization
- **Secure Session Handling**: Flask-based session security

### 📧 Email Integration
- **SMTP Configuration**: Send contact form notifications via email
- **Auto-responders**: Automatic confirmation emails to visitors
- **Secure Connection**: SSL/TLS encrypted email transmission

## Tech Stack

### Backend
- **Flask**: Python web framework
- **Session Management**: Secure user sessions
- **File Upload**: Local file system with organized structure

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with TailwindCSS
- **JavaScript**: Interactive features and animations
- **Font Awesome**: Icon library
- **AOS (Animate On Scroll)**: Scroll animations

### External Services
- **Google reCAPTCHA v2**: Bot protection
- **SMTP**: Email delivery service
- **Font Awesome**: Icon CDN

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Email account with SMTP access

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd portfolio-main
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   
   Create a `.env` file with the following variables:
   ```env
   # Flask Configuration
   FLASK_SECRET_KEY=your-unique-secret-key
   ADMIN_PASSWORD=your-secure-admin-password

   # Email Configuration
   GMAIL_USER=your-email@example.com
   GMAIL_APP_PASSWORD=your-app-password

   # reCAPTCHA Configuration
   RECAPTCHA_SITE_KEY=your-recaptcha-site-key
   RECAPTCHA_SECRET=your-recaptcha-secret-key
   ```

4. **Email Setup**
   - Configure your email provider for SMTP access
   - Generate app passwords if required (e.g., Gmail App Password)
   - Update email credentials in `.env` file

5. **reCAPTCHA Setup**
   - Visit Google reCAPTCHA Console
   - Create a new reCAPTCHA v2 site
   - Add your domain and localhost for development
   - Copy keys to your `.env` file

## Running the Application

### Development Mode
```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

### Production Deployment
For production deployment, use a WSGI server:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Usage

### Portfolio Features
- **Home Section**: Hero area with personal information
- **About Section**: Detailed bio and CV download
- **Skills Section**: Technical skills with proficiency indicators
- **Projects Section**: Portfolio projects with images and GitHub links
- **Contact Section**: Contact form with social media links

### Admin Panel Access
1. Navigate to `/admin` on your application
2. Use the admin password (configured in `.env`)
3. Manage content through the intuitive admin interface

### Content Management
The admin panel allows you to:
- **Site Information**: Update site title, tagline, and brand
- **Social Links**: Add/edit social media links
- **About Section**: Modify your bio and personal information
- **Skills**: Add/edit technical skills with proficiency levels
- **Projects**: Add new projects with images, descriptions, and GitHub links
- **File Uploads**: Upload project images and assets

### Contact Form Features
Visitors can:
- Fill out the contact form with their details
- Verify they're human using reCAPTCHA
- Receive automatic confirmation emails
- Send messages directly to your configured email

## Configuration

### Environment Variables
| Variable | Description | Required |
|----------|-------------|----------|
| `FLASK_SECRET_KEY` | Flask secret key for sessions | Yes |
| `ADMIN_PASSWORD` | Admin panel password | Yes |
| `GMAIL_USER` | Email address for sending emails | Yes |
| `GMAIL_APP_PASSWORD` | Email app password | Yes |
| `RECAPTCHA_SITE_KEY` | reCAPTCHA site key | Recommended |
| `RECAPTCHA_SECRET` | reCAPTCHA secret key | Recommended |

### Customization Options
- **Styling**: Modify CSS files in `static/css/`
- **Templates**: Edit HTML templates in `templates/`
- **Content**: Update JSON data in `static/data/content.json`
- **Images**: Upload files to `static/uploads/`

## Project Structure

```
portfolio-main/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables (not tracked)
├── static/               # Static assets
│   ├── css/             # Custom stylesheets
│   │   └── custom.css   # Main styling
│   ├── js/              # JavaScript files
│   │   └── main.js      # Main JavaScript functionality
│   ├── data/            # JSON data files
│   │   └── content.json # Portfolio content data
│   └── uploads/         # Uploaded images and files
│       ├── projects/    # Project images
│       ├── photo.jpeg   # Profile photo
│       └── muhammadmoizahmed_.pdf # Resume/CV
└── templates/           # HTML templates
    ├── base.html        # Base template with navigation
    ├── index.html       # Main portfolio page
    ├── login.html       # Admin login page
    └── admin.html       # Admin panel interface
```

## Security Considerations

1. **Change Default Credentials**: Always change default passwords
2. **Use HTTPS**: Deploy with SSL/TLS in production
3. **Environment Variables**: Never commit `.env` files to version control
4. **reCAPTCHA**: Configure reCAPTCHA to prevent spam
5. **Regular Updates**: Keep dependencies updated

## Troubleshooting

### Common Issues

1. **Email Not Sending**
   - Check email credentials and app passwords
   - Verify SMTP settings and ports
   - Check firewall/network settings

2. **reCAPTCHA Not Working**
   - Verify domain configuration in reCAPTCHA console
   - Check API keys are correct
   - Ensure proper domain registration

3. **Upload Issues**
   - Check `static/uploads/` directory permissions
   - Verify file size limits
   - Ensure proper file formats

4. **Admin Login Problems**
   - Verify password in `.env` file
   - Check Flask secret key
   - Clear browser cookies/sessions

## Development

### Adding New Features
1. Add routes in `app.py`
2. Create corresponding templates
3. Update admin panel if needed
4. Test thoroughly

### Styling Customization
- Edit `static/css/custom.css` for custom styles
- Use TailwindCSS classes for rapid development
- Maintain responsive design principles
- Test across different browsers and devices

## License

This project is open source and available under the MIT License.
