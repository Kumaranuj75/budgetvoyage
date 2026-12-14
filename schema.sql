-- 1. Create and select the database
CREATE DATABASE IF NOT EXISTS budget_voyage;
USE budget_voyage;

-- 2. Create the destinations table
CREATE TABLE IF NOT EXISTS destinations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    starting_location VARCHAR(100) NOT NULL,
    cost DECIMAL(10, 2) NOT NULL,
    distance_km INT NOT NULL,
    duration_days INT NOT NULL,
    rating DECIMAL(2, 1) DEFAULT 4.5,
    description TEXT,
    image_url VARCHAR(255)
);

-- 3. Reset table rows before inserting sample suggestions
TRUNCATE TABLE destinations;

-- 4. Insert your curated destination suggestions
INSERT INTO destinations (
    name,
    location,
    starting_location,
    cost,
    distance_km,
    duration_days,
    rating,
    description,
    image_url
) VALUES
(
    'Goa Beach Getaway',
    'Goa, India',
    'Delhi',
    15000.00,
    600,
    4,
    4.8,
    'Sun-kissed palm beaches, watersports, and vibrant coastal culture.',
    'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?q=80&w=800&auto=format&fit=crop'
),
(
    'Manali Hill Retreat',
    'Himachal Pradesh, India',
    'Delhi',
    12000.00,
    500,
    5,
    4.9,
    'Scenic mountain valleys, snow peaks, and peaceful pine forest retreats.',
    'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?q=80&w=800&auto=format&fit=crop'
),
(
    'Jaipur Cultural Tour',
    'Rajasthan, India',
    'Delhi',
    8000.00,
    300,
    3,
    4.7,
    'Explore majestic pink-city palaces, grand forts, and royal heritage.',
    'https://images.unsplash.com/photo-1477587458883-47145ed94245?q=80&w=800&auto=format&fit=crop'
),
(
    'Kerala Backwaters',
    'Kerala, India',
    'Mumbai',
    20000.00,
    1200,
    6,
    4.9,
    'Serene houseboat cruises along lush palm-lined tropical waterways.',
    'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?q=80&w=800&auto=format&fit=crop'
),
(
    'Gokarna Beach Trek',
    'Karnataka, India',
    'Goa',
    6000.00,
    140,
    3,
    4.8,
    'Peaceful cliffside beaches, Om Beach sunset views, and coastal trails.',
    'https://images.unsplash.com/photo-1590523277543-a94d2e4eb00b?q=80&w=800&auto=format&fit=crop'
),
(
    'Darjeeling Tea & Hills',
    'West Bengal, India',
    'Kolkata',
    11000.00,
    620,
    4,
    4.8,
    'Mountain views, toy train ride, and cool hill-station mornings.',
    'https://images.unsplash.com/photo-1544735716-392fe2489ffa?q=80&w=800&auto=format&fit=crop'
);