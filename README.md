# Video Streaming Backend (Microservices Architecture)

## Overview

This project is a microservices-based video streaming backend built
using FastAPI and Django. It is designed to handle user authentication,
video uploads, video processing, and scalable content delivery.

The system separates responsibilities across services to ensure
scalability, maintainability, and production-level architecture.

------------------------------------------------------------------------

## Architecture

The backend is divided into multiple services:

-   **FastAPI Service**
    -   Handles authentication
    -   User login and registration
    -   Token-based authorization
    -   Authentication uses public/private key loading
    -   Manages user-related logic
-   **Django Service**
    -   Handles video uploads
    -   Processes videos in chunks
    -   Generates multiple video qualities (adaptive streaming ready)
    -   Stores metadata

------------------------------------------------------------------------

## Message Communication

-   Services communicate using **RabbitMQ**
-   Implemented with **Pika client**
-   Ensures asynchronous task processing between services

------------------------------------------------------------------------

## Background Processing

-   **Celery** is used for:
    -   Video chunk processing
    -   Multi-quality encoding
    -   Background upload tasks
-   **Redis** used as:
    -   Cache layer
    -   Celery broker / result backend (if configured)

------------------------------------------------------------------------

## Storage & CDN

-   Videos uploaded to **AWS S3**
-   Served through a **CDN** for optimized content delivery
-   Chunk-based upload for scalability and performance

------------------------------------------------------------------------

## Databases

-   PostgreSQL used for both services
-   Separate databases for:
    -   Authentication service (FastAPI)
    -   Video service (Django)

This ensures isolation and service independence.

------------------------------------------------------------------------

## DevOps & Deployment

-   Dockerized services
-   Container-based architecture
-   Environment-based configuration
-   Designed for scalable cloud deployment

------------------------------------------------------------------------

## Tech Stack

-   FastAPI
-   Django
-   Celery
-   RabbitMQ (Pika)
-   Redis
-   PostgreSQL
-   AWS S3
-   CDN
-   Docker

------------------------------------------------------------------------

## Key Features

-   Microservices architecture
-   JWT-based authentication
-   Asynchronous video processing
-   Multi-quality video chunk generation
-   CDN-backed video delivery
-   Service-to-service communication
-   Scalable containerized setup

------------------------------------------------------------------------

## Purpose

This project was built to:

-   Understand microservices design patterns
-   Implement distributed service communication
-   Handle large media uploads efficiently
-   Integrate background task processing
-   Deploy production-ready backend architecture

------------------------------------------------------------------------
 
