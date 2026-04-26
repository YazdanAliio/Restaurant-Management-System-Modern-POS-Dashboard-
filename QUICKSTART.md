# Restaurant Management System - Quick Start Guide

## Overview
A modern POS (Point-of-Sale) dashboard built with **CustomTkinter** for terminal-based restaurant management.

## Features
- **Modern Dark-Themed GUI** with sidebar navigation
- **Customer Management** – Add, update, remove customers with analytics
- **Table Management** – Track table occupancy and availability
- **Order Management** – Create and manage DineIn, Takeaway, and Delivery orders
- **Live Analytics** – Revenue tracking, order distribution, and customer insights
- **Sample Data** – Pre-loaded with 12 customers, 10 tables, and 12 sample orders

## Running the Application

### Option 1: Launch GUI (Recommended)
```bash
python gui.py
```
This starts the modern CustomTkinter dashboard with sample data pre-loaded.

### Option 2: Terminal-Based Interface
```bash
python implementation.py
```
Runs the original terminal-based menu system.

## File Structure
- `implementation.py` – Core backend (Customer, Table, Order classes & logic)
- `gui.py` – Modern GUI wrapper with CustomTkinter
- `data_loader.py` – Data import/export utilities
- `sample_data.json` – Pre-loaded customer, order, and table data (JSON format)
- `sample_data.xml` – Same data in XML format

## Sample Data
On startup, the GUI automatically loads:
- **12 Customers** (C001–C012) with contact details
- **10 Tables** with varying capacities (2–8 seats)
- **12 Sample Orders** including:
  - DineIn orders (assigned to specific tables)
  - Takeaway orders
  - Delivery orders with addresses and times

## Key Sections

### Dashboard
- Live summary of customers, orders, and tables
- Quick metrics overview

### Customers
- **Left Panel**: Add/update/remove customers
- **Right Panel**: Customer insights with avg orders and top customer

### Tables
- **Left Panel**: Table assignment and release controls
- **Right Panel**: Occupancy metrics, capacity tracking

### Orders
- **Left Panel**: Create new orders (DineIn/Takeaway/Delivery)
- **Right Panel**: Order analytics showing revenue, distribution by type
- **Bottom**: Active orders list with item details and totals

## Data Persistence
Sample data loads from `sample_data.json` on every startup. To modify startup data:
1. Edit `sample_data.json` or `sample_data.xml`
2. Restart the application

Changes made in the GUI are held in memory during the session.

## Design & Styling
- **Color Scheme**: Deep navy (#1a1a2e) with warm amber accents (#ff9f1c)
- **Components**: Rounded card layouts, progress bars, hover effects
- **Responsive**: Adapts to window resizing

## Backend Preservation
All core business logic in `implementation.py` remains untouched – the GUI is purely a presentation layer.
