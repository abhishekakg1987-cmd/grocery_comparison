# Vedarsh Grocery Price Compare

This project is a real-time price comparison engine for popular Indian grocery delivery platforms. It allows users to compare product prices across **Blinkit, Zepto, BigBasket, and Swiggy Instamart** simultaneously.

![Vedarsh Landing Page](C:/Users/Aarshena/.gemini/antigravity/brain/f89f9857-3e95-43cd-960d-4add330da2cf/vedarsh_landing_1774703517024.png)

## 1. Project Overview & Benefits
The **Vedarsh Grocery Price Compare** application is designed to solve the problem of price fragmentation across multiple quick-commerce apps. Instead of manually checking four different apps, users can enter a search term once and see the best deals across all platforms.

### Key Benefits:
- **Save Money:** Instantly identify which platform offers the lowest price for your specific brand and quantity.
- **Save Time:** One search query triggers parallel scrapers across all four platforms, returning results in seconds.
- **Location Awareness:** Automatically uses your browser's GPS location to find products available in your specific neighborhood.
- **Smart Sorting:** Automatically sorts results from Low to High price for each platform individually.
- **Optimized for BigBasket:** Uses specialized query parameters (`sort=pricelth`) to leverage native platform sorting for more accurate results.

## 2. Technologies Used & Their Benefits

### Backend:
- **FastAPI (Python):** A modern, high-performance web framework. It provides extremely fast request handling and easy integration with asynchronous tasks.
- **Playwright (Chromium):** An advanced automation library used for web scraping. Unlike simple HTTP scrapers, Playwright can render JavaScript, which is essential for modern React/Next.js based apps like Swiggy and Zepto.
- **Playwright-Stealth:** A specialized plugin that helps bypass anti-bot detections by mimicking human browser behavior (handling headers, TLS fingerprints, etc.).

### Frontend:
- **Vanilla HTML5 & CSS3:** Used to build a "Glassmorphism" premium design without the overhead of heavy frameworks, ensuring nearly instant page loads.
- **Modern JavaScript (ES6+):** Handles real-time sorting, location acquisition (navigator.geolocation), and asynchronous API calls.

## 3. How to Run

### Prerequisites:
- Python 3.9 or higher
- Node.js (for Playwright browser installation)

### Installation:
1. **Clone the repository** and navigate to the project folder.
2. **Create a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   playwright install chromium
   ```

### Execution:
#### Using Visual Studio Code (Recommended):
- Open the project folder in VS Code.
- Go to the **Run and Debug** tab (`Ctrl+Shift+D`).
- Choose **"Run Grocery Server"** and press `F5`.

#### Using Terminal:
1. Navigate to the `server` directory:
   ```powershell
   cd server
   ```
2. Start the FastAPI server:
   ```powershell
   ..\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
   ```
3. Open your browser and go to: `http://localhost:8000`

---
*Note: Upon first launch, the browser will ask for location permission. Granting this ensures the results are accurate for your city.*
