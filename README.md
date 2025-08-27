# Central University News - Full Web Application

A modern, feature-rich news platform built with Django, designed for universities and educational institutions to share news, articles, and updates with their community.

## 🌟 Features

### Core Features
- **News Management**: Create, edit, and publish articles with rich text editor
- **User Authentication**: Secure user registration, login, and profile management
- **Categories & Tags**: Organize content with categories and searchable tags
- **Media Support**: Upload images and videos for articles
- **Comments System**: Interactive commenting with moderation
- **Search Functionality**: Advanced search with filters and pagination
- **Responsive Design**: Mobile-first design that works on all devices

### Advanced Features
- **API Endpoints**: RESTful API for mobile apps and integrations
- **Newsletter Subscription**: Email newsletter system
- **Social Sharing**: Share articles on social media platforms
- **View Analytics**: Track article views and popularity
- **SEO Optimized**: Meta tags, sitemaps, and search engine friendly URLs
- **Admin Dashboard**: Comprehensive admin interface with analytics
- **Email Notifications**: Automated email notifications
- **Security Features**: CSRF protection, XSS prevention, and secure headers

### Technical Features
- **Modern UI/UX**: Bootstrap 5 with custom styling
- **Rich Text Editor**: CKEditor for content creation
- **File Management**: Secure file uploads with validation
- **Caching**: Optimized performance with caching
- **Logging**: Comprehensive logging system
- **Production Ready**: Configured for production deployment

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd central_news
   ```

2. **Run the deployment script**
   ```bash
   python deploy.py
   ```
   
   This script will:
   - Install all dependencies
   - Set up the database
   - Create necessary directories
   - Collect static files
   - Create a superuser account

3. **Start the development server**
   ```bash
   python manage.py runserver
   ```

4. **Access the application**
   - Main site: http://localhost:8000
   - Admin panel: http://localhost:8000/admin

## 📁 Project Structure

```
central_news/
├── django_news/          # Django project settings
├── newsApp/              # Main application
│   ├── models.py         # Database models
│   ├── views.py          # View logic
│   ├── forms.py          # Form definitions
│   ├── admin.py          # Admin interface
│   ├── urls.py           # URL routing
│   └── templates/        # HTML templates
├── static/               # Static files (CSS, JS, images)
├── media/                # User uploaded files
├── logs/                 # Application logs
├── requirements.txt      # Python dependencies
├── manage.py            # Django management script
├── deploy.py            # Deployment automation script
└── README.md            # This file
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# Social Media URLs (optional)
SOCIAL_FACEBOOK=https://facebook.com/yourpage
SOCIAL_TWITTER=https://twitter.com/yourhandle
SOCIAL_INSTAGRAM=https://instagram.com/yourhandle
SOCIAL_YOUTUBE=https://youtube.com/yourchannel
```

### Database Configuration

The application uses SQLite by default. For production, consider using PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 🎯 Usage Guide

### For Administrators

1. **Access Admin Panel**
   - Go to http://localhost:8000/admin
   - Login with your superuser credentials

2. **Manage Categories**
   - Create and organize content categories
   - Set category status (active/inactive)

3. **Manage Posts**
   - Create, edit, and publish articles
   - Upload media files
   - Set featured posts
   - Moderate comments

4. **Site Settings**
   - Configure site information
   - Set up social media links
   - Add analytics code
   - Manage newsletter subscriptions

### For Content Creators

1. **Create an Account**
   - Register at http://localhost:8000/register
   - Verify your email address

2. **Create Articles**
   - Use the rich text editor for content
   - Add images and videos
   - Set categories and tags
   - Preview before publishing

3. **Manage Your Content**
   - View your published articles
   - Edit existing posts
   - Monitor comments and engagement

### For Readers

1. **Browse Content**
   - Explore articles by category
   - Use the search function
   - Read featured posts

2. **Engage with Content**
   - Leave comments on articles
   - Share articles on social media
   - Subscribe to the newsletter

## 🔌 API Endpoints

The application provides RESTful API endpoints:

- `GET /api/posts/` - List all published posts
- `GET /api/posts/{id}/` - Get specific post details
- `GET /api/categories/` - List all categories
- `POST /ajax/like-post/` - Like a post
- `POST /ajax/share-post/` - Share a post

### API Authentication

API endpoints support session authentication and basic authentication for programmatic access.

## 🛠️ Customization

### Styling

The application uses Bootstrap 5 with custom CSS. To customize the appearance:

1. Edit `static/style.css`
2. Modify Bootstrap variables in `static/scss/`
3. Update templates in `newsApp/templates/`

### Adding Features

1. **New Models**: Add to `newsApp/models.py`
2. **New Views**: Add to `newsApp/views.py`
3. **New Templates**: Create in `newsApp/templates/`
4. **New URLs**: Add to `newsApp/urls.py`

### Extending Functionality

The application is designed to be easily extensible:

- **Custom User Model**: Extend the User model for additional fields
- **Custom Admin**: Add custom admin actions and views
- **Custom Forms**: Create specialized forms for different content types
- **Custom Templates**: Override default templates for custom styling

## 🚀 Production Deployment

### Recommended Stack

- **Web Server**: Nginx
- **WSGI Server**: Gunicorn
- **Database**: PostgreSQL
- **Cache**: Redis
- **File Storage**: AWS S3 (optional)
- **SSL**: Let's Encrypt

### Deployment Steps

1. **Prepare Server**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip nginx postgresql redis-server
   ```

2. **Deploy Application**
   ```bash
   git clone <repository-url>
   cd central_news
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python deploy.py
   ```

3. **Configure Nginx**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location /static/ {
           alias /path/to/central_news/staticfiles/;
       }
       
       location /media/ {
           alias /path/to/central_news/media/;
       }
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

4. **Set up SSL**
   ```bash
   sudo certbot --nginx -d yourdomain.com
   ```

5. **Configure Gunicorn**
   ```bash
   gunicorn --bind 127.0.0.1:8000 django_news.wsgi:application
   ```

## 🔒 Security Considerations

- **SECRET_KEY**: Use a strong, unique secret key
- **DEBUG**: Set to False in production
- **ALLOWED_HOSTS**: Configure properly for your domain
- **HTTPS**: Always use HTTPS in production
- **File Uploads**: Validate and sanitize uploaded files
- **User Input**: Sanitize all user inputs
- **Dependencies**: Keep dependencies updated

## 📊 Performance Optimization

- **Database**: Use database indexes for frequently queried fields
- **Caching**: Implement Redis caching for expensive operations
- **Static Files**: Use CDN for static file delivery
- **Images**: Optimize and compress images
- **Database Queries**: Use select_related and prefetch_related
- **Pagination**: Implement pagination for large datasets

## 🐛 Troubleshooting

### Common Issues

1. **Migration Errors**
   ```bash
   python manage.py makemigrations --empty newsApp
   python manage.py migrate --fake-initial
   ```

2. **Static Files Not Loading**
   ```bash
   python manage.py collectstatic --clear
   ```

3. **Permission Errors**
   ```bash
   chmod -R 755 media/
   chmod -R 755 staticfiles/
   ```

4. **Database Issues**
   ```bash
   python manage.py dbshell
   ```

### Logs

Check application logs in the `logs/` directory for detailed error information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting section

## 🔄 Updates

To update the application:

1. Pull the latest changes
2. Install new dependencies
3. Run migrations
4. Collect static files
5. Restart the application

```bash
git pull origin main
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart your-app
```

---

**Central University News** - Empowering educational institutions with modern news management solutions. 