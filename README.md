
# Auth Service - Complete Documentation

## Overview

The Auth Service is a Django-based microservice that handles authentication, authorization, and user management for the multivendor e-commerce platform. It provides JWT-based authentication, role-based access control, and user profile management.


## Features

### 🔐 Authentication & Authorization
- JWT Token Authentication with access and refresh tokens
- Role-Based Access Control (Admin, Vendor, Customer)
- OAuth2 Social Authentication (Google, Facebook)
- Email Verification system
- Password Reset functionality
- Token Blacklisting for secure logout

### 👥 User Management
- Custom User Model with email as username
- User Profiles with extended information
- Vendor Profiles for business information
- Social Accounts integration
- User Registration & Onboarding

### 🔒 Security Features
- Password Validation with Django's built-in validators
- HTTPS-only Cookies for token storage
- CORS Configuration for frontend integration
- Rate Limiting on authentication endpoints
- Secure Token Storage with Redis blacklisting



# ⚙️ Environment Setup Guide

This document explains how to set up the environment variables required for the **Django Authentication Service**.

---

## 🚀 Quick Start

### 1. Create `.env` File

Create a file named `.env` in your project root directory and add the following environment variables:

```bash
# ============================
# Django Configuration
# ============================
DEBUG=True
SECRET_KEY=your-super-secret-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# ============================
# Database Configuration
# ============================
DB_NAME=auth_service
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# ============================
# Redis Configuration
# ============================
REDIS_URL=redis://localhost:6379/0

# ============================
# JWT Configuration
# ============================
JWT_ACCESS_LIFETIME=60
JWT_REFRESH_LIFETIME=10080

# ============================
# Email Configuration
# ============================
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourapp.com

# ============================
# OAuth Configuration
# ============================
GOOGLE_OAUTH2_CLIENT_ID=your-google-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=your-google-client-secret
FACEBOOK_OAUTH2_CLIENT_ID=your-facebook-client-id
FACEBOOK_OAUTH2_CLIENT_SECRET=your-facebook-client-secret

# ============================
# Service URLs
# ============================
PRODUCT_SERVICE_URL=http://localhost:8001
ORDER_SERVICE_URL=http://localhost:8002
FRONTEND_URL=http://localhost:3000

```
## API Endpoints

### Authentication Endpoints


| Method | Endpoint | Description | Authentication |
| :------ | :-------- | :------------ | :---------------- |
| **POST** | `/api/auth/register/` | User registration | None |
| **POST** | `/api/auth/login/` | User login | None |
| **POST** | `/api/auth/logout/`| User logout| Required |
| **POST** | `/api/auth/refresh/`| Refresh token | None | 
| **POST** | `/api/auth/verify-email/` | Verify email | None |
| **POST** | `/api/auth/password-reset/	`| Request password reset| None |
| **POST** | /api/auth/password-reset/confirm/ | Confirm password reset	 | None|

## 👥 User Management Endpoints

| Method | Endpoint | Description | Authentication |
| :------ | :-------- | :------------ | :---------------- |
| **GET** | `/api/auth/profile/` | Get user profile | Required |
| **PUT** | `/api/auth/profile/` | Update user profile | Required |
| **POST** | `/api/auth/change-password/` | Change user password | Required |
| **GET** | `/api/auth/profile/vendor/` | Get vendor profile | Vendor |
| **PUT** | `/api/auth/profile/vendor/` | Update vendor profile | Vendor |







## ⚡ Usage Examples

### 1. 🧾 User Registration

```javascript
// Register a new user
const response = await fetch('http://localhost:8000/api/auth/register/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        email: 'vendor@example.com',
        password: 'securepassword123',
        password2: 'securepassword123',
        first_name: 'John',
        last_name: 'Doe',
        user_type: 'vendor',
        phone_number: '+1234567890'
    })
});

const data = await response.json();
console.log(data);

```

### 2. 🔑 User Login

```javascript
// Login and get tokens
const response = await fetch('http://localhost:8000/api/auth/login/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        email: 'vendor@example.com',
        password: 'securepassword123'
    })
});

const data = await response.json();
const { access, refresh, user } = data;

// Store tokens securely
localStorage.setItem('access_token', access);
localStorage.setItem('refresh_token', refresh);

```

### 3. 🧠 Making Authenticated Requests

```javascript
// Example: Get user profile
const response = await fetch('http://localhost:8000/api/auth/profile/', {
    method: 'GET',
    headers: {
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        'Content-Type': 'application/json'
    }
});

const profile = await response.json();
console.log(profile);

```

### 4. 🔄 Token Refresh

```javascript
// Refresh access token
const response = await fetch('http://localhost:8000/api/auth/refresh/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        refresh: localStorage.getItem('refresh_token')
    })
});

const data = await response.json();
localStorage.setItem('access_token', data.access);


```
## 🧩 User Roles & Permissions

### 🎭 Role Definitions

| **Role** | **Description** | **Permissions** |
|-----------|-----------------|-----------------|
| **Customer** | Regular shopping user | Browse products, place orders, manage profile |
| **Vendor** | Business seller | Manage products, view sales, manage payouts |
| **Admin** | Platform administrator | Manage users, vendors, platform settings |


## 🔒 Permission Classes

Below is an example of how role-based permission classes are used in the **Auth Service** views.

```python
# Example usage in views
from apps.users.permissions import IsAdminUser, IsVendorUser, IsCustomerUser
from rest_framework.views import APIView
from rest_framework.response import Response

class AdminView(APIView):
    permission_classes = [IsAdminUser]
    # Only admin users can access
    def get(self, request):
        return Response({"message": "Welcome Admin!"})

class VendorView(APIView):
    permission_classes = [IsVendorUser]
    # Only vendor users can access
    def get(self, request):
        return Response({"message": "Welcome Vendor!"})

class CustomerView(APIView):
    permission_classes = [IsCustomerUser]
    # Only customer users can access
    def get(self, request):
        return Response({"message": "Welcome Customer!"})



``````
## 🌐 Google OAuth2 Setup

Follow these steps to configure Google OAuth2 authentication in the Auth Service.

### 🔧 Create Google OAuth2 Credentials

1. Go to the [**Google Cloud Console**](https://console.cloud.google.com/).  
2. Create a **new project** or select an **existing one**.  
3. Navigate to **APIs & Services → Library** and **enable the Google+ API** (or “Google People API” for newer versions).  
4. Go to **APIs & Services → Credentials**.  
5. Click **“Create Credentials” → “OAuth 2.0 Client IDs.”**  
6. Choose **Web Application** as the application type.  
7. Add **Authorized Redirect URIs**, for example:  

## ⚙️ Configure Environment

Add the following Google OAuth2 credentials to your `.env` file:

```bash
# ============================
# Google OAuth2 Configuration
# ============================
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY=your-google-client-id
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET=your-google-client-secret
```

## 🌐 Facebook OAuth2 Setup

Follow these steps to configure Facebook OAuth2 authentication in the Auth Service.

### 🔧 Create Facebook App

1. Go to the [**Facebook Developers Console**](https://developers.facebook.com/).  
2. Click **“Create App”** and choose **Consumer** type.  
3. Add the **Facebook Login** product to your app.  
4. Under **Facebook Login → Settings**, configure the **Valid OAuth Redirect URIs**, for example: 

### ⚙️ Configure Environment

Add the following environment variables to your `.env` file:

```bash
# ============================
# Facebook OAuth2 Configuration
# ============================
SOCIAL_AUTH_FACEBOOK_KEY=your-facebook-app-id
SOCIAL_AUTH_FACEBOOK_SECRET=your-facebook-app-secret

``````

## Appendix

Any additional information goes here

## 🛡️ Security Best Practices

### 1. 🔑 Token Management

Use secure JWT configuration in your `settings.py` to ensure token safety and proper session handling.

```python
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
}

```

### 2. 🔒 Password Validation

Use Django’s built-in password validators to enforce strong password policies and enhance account security.

```python
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
```

### 3. 🌍 CORS Configuration

Enable Cross-Origin Resource Sharing (CORS) to allow secure communication between your frontend (e.g., React, Vue) and the Django backend.

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://yourproductiondomain.com",
]

CORS_ALLOW_CREDENTIALS = True

```
## 🧪 Testing

Ensure everything is working correctly by running the test suite and verifying key API endpoints.

---

### 🧰 Run Test Suite

Run all authentication and user-related tests:

```bash
python manage.py test apps.users apps.auth --verbosity=2

```

## 🌐 Test API Endpoints

You can test the Auth Service endpoints using **cURL**.

```bash
# Register a new user
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"testpass123","password2":"testpass123","first_name":"Test","last_name":"User","user_type":"customer"}'

  ```
```bash
# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"testpass123"}'
  ```


## 📊 Monitoring & Logging

Configure logging in Django to monitor application behavior and capture important events.

### 📝 Logging Configuration

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'auth_service.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

```

## 🩺 Health Check Endpoint

Use the health check endpoint to monitor if the Auth Service is running correctly.

### Endpoint

| Method | Endpoint | Response |
|--------|----------|----------|
| GET    | `/health/` | `{"status": "healthy", "timestamp": "2023-01-01T00:00:00Z"}` |

### Example Request

```bash
curl -X GET http://localhost:8000/health/

```

## 🚀 Deployment

Follow these steps and best practices when deploying the Auth Service to production.

### ✅ Production Checklist

1. **Set `DEBUG=False`**  
   Ensure Django is running in production mode to prevent sensitive information leaks.

2. **Generate a new `SECRET_KEY`**  
   Use a secure, random key instead of the development key.

3. **Configure Production Database**  
   Use a robust database like PostgreSQL with proper credentials and network security.

4. **Set up SSL Certificates**  
   Enable HTTPS using certificates from Let’s Encrypt or another trusted CA.

5. **Configure Production Email Service**  
   Replace console/email-backend settings with SMTP, SendGrid, or other reliable providers.

6. **Set up Monitoring and Logging**  
   Use logging, Sentry, or ELK Stack to monitor errors and performance.

7. **Configure Backup Strategy**  
   Regularly back up your database, media files, and critical configurations.

8. **Set up CI/CD Pipeline**  
   Automate testing, build, and deployment processes using GitHub Actions, GitLab CI, or Jenkins.

## ⚙️ Environment Variables for Production

Add the following variables to your **production `.env` file**:

```bash
# ============================
# Django Configuration
# ============================
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com

# ============================
# Production Database
# ============================
DB_NAME=production_auth
DB_USER=your_production_user
DB_PASSWORD=your_strong_password
DB_HOST=your-production-db-host
DB_PORT=5432

# ============================
# Production Redis
# ============================
REDIS_URL=redis://your-redis-host:6379/0

# ============================
# Production Email
# ============================
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key
```


## 🛠️ Troubleshooting

### Common Issues

#### 1. Database Connection Issues
- Check database credentials in `.env`.
- Verify the database server is running.
- Ensure all migrations are applied (`python manage.py migrate`).

#### 2. Token Validation Failures
- Verify token expiration times.
- Check token blacklisting in Redis.
- Validate the JWT secret key.

#### 3. Email Delivery Problems
- Check email configuration in `.env`.
- Verify SMTP credentials.
- Inspect spam/junk folders.

#### 4. CORS Issues
- Verify frontend URLs are listed in `CORS_ALLOWED_ORIGINS`.
- Ensure credentials configuration matches frontend requirements.

---

## 📞 Support

For issues and questions:  
- Check logs in `auth_service.log`.
- Verify all environment variables are set correctly.
- Test individual service components.
- Consult API documentation at `/swagger/`.

---

## 📖 API Documentation

Access interactive API documentation:  
- **Swagger UI:** [http://localhost:8000/swagger/](http://localhost:8000/swagger/)  
- **ReDoc:** [http://localhost:8000/redoc/](http://localhost:8000/redoc/)

---

## 🤝 Contributing

Follow these guidelines when contributing to the Auth Service:

- Follow the **PEP 8 style guide**.
- Write tests for new features.
- Update documentation as needed.
- Use **meaningful commit messages**.
- Create **pull requests** for review and merging.


