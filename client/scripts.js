document.addEventListener('DOMContentLoaded', () => {
    const searchForm = document.getElementById('searchForm');
    const searchInput = document.getElementById('searchInput');
    const loader = document.getElementById('loader');
    const resultsSection = document.getElementById('resultsSection');
    const resultsGrid = document.getElementById('resultsGrid');
    const sortSelect = document.getElementById('sortSelect');
    
    let currentResults = [];

    // Store the user's GPS coordinates once fetched
    let userLat = null;
    let userLon = null;

    // Request location on page load (silent - don't block UI)
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (pos) => {
                userLat = pos.coords.latitude;
                userLon = pos.coords.longitude;
                console.log(`Location acquired: ${userLat}, ${userLon}`);
            },
            (err) => {
                console.warn('Location denied or unavailable, using IP-based location.');
            },
            { timeout: 8000 }
        );
    }

    // Form submission handler
    searchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const query = searchInput.value.trim();
        if (!query) return;

        // UI State: Show loader, hide results
        resultsSection.classList.add('hidden');
        resultsGrid.innerHTML = '';
        loader.classList.remove('hidden');

        try {
            // Build URL with optional location params
            let apiUrl = `/api/search?q=${encodeURIComponent(query)}`;
            if (userLat !== null && userLon !== null) {
                apiUrl += `&lat=${userLat}&lon=${userLon}`;
            }
            
            const response = await fetch(apiUrl);
            
            if (!response.ok) {
                throw new Error('Failed to fetch results');
            }

            const data = await response.json();
            currentResults = data.results || [];
            
            // Sort conceptually by price initially if sortSelect is set to ascending
            sortAndRenderResults();
            
            loader.classList.add('hidden');
            resultsSection.classList.remove('hidden');
        } catch (error) {
            console.error('Search error:', error);
            loader.classList.add('hidden');
            resultsSection.classList.remove('hidden');
            resultsGrid.innerHTML = `
                <div class="error-message" style="grid-column: 1 / -1;">
                    <p>Sorry, an error occurred while searching. The servers might be overloaded or anti-bot protections blocked the request.</p>
                </div>
            `;
        }
    });

    // Sort selection handler
    sortSelect.addEventListener('change', () => {
        sortAndRenderResults();
    });

    function sortAndRenderResults() {
        const sortMode = sortSelect.value;
        
        // Group results by platform
        const grouped = {};
        currentResults.forEach(item => {
            if (!grouped[item.platform]) grouped[item.platform] = [];
            grouped[item.platform].push(item);
        });

        // Sort within each group
        Object.keys(grouped).forEach(platform => {
            grouped[platform].sort((a, b) => {
                const priceA = parseFloat(a.price.replace(/[^\d.]/g, '')) || 0;
                const priceB = parseFloat(b.price.replace(/[^\d.]/g, '')) || 0;
                
                if (sortMode === 'price-asc') return priceA - priceB;
                if (sortMode === 'price-desc') return priceB - priceA;
                return 0;
            });
        });

        renderGroupedGrid(grouped);
    }

    function renderGroupedGrid(grouped) {
        resultsGrid.innerHTML = '';
        
        const platforms = Object.keys(grouped).sort();
        
        if (platforms.length === 0) {
            resultsGrid.innerHTML = `
                <div class="error-message" style="grid-column: 1 / -1; background: var(--card-bg); border-color: var(--border-color); color: var(--text-primary);">
                    <p>No results found. Try a different search term.</p>
                </div>
            `;
            return;
        }

        platforms.forEach(platform => {
            // Create platform header/section
            const section = document.createElement('div');
            section.className = 'platform-section';
            section.style.gridColumn = "1 / -1";
            section.innerHTML = `
                <h2 class="platform-title platform-${platform.toLowerCase()}">${platform} Results</h2>
                <div class="platform-grid"></div>
            `;
            
            const grid = section.querySelector('.platform-grid');
            
            grouped[platform].forEach((item, index) => {
                const card = document.createElement('div');
                card.className = 'item-card';
                card.style.animationDelay = `${index * 0.1}s`;
                
                const imgSrc = item.image || 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" fill="%2394a3b8"><rect width="100" height="100" fill="%231e293b" /><text x="50" y="50" font-family="sans-serif" font-size="14" fill="%2364748b" text-anchor="middle" dominant-baseline="middle">No Image</text></svg>';
                
                card.innerHTML = `
                    <img src="${imgSrc}" alt="${item.name}" class="item-image" onerror="this.src='data:image/svg+xml;utf8,<svg xmlns=\\'http://www.w3.org/2000/svg\\' width=\\'100\\' height=\\'100\\' fill=\\'%2394a3b8\\'><rect width=\\'100\\' height=\\'100\\' fill=\\'%231e293b\\' /></svg>'">
                    <h3 class="item-name">${item.name}</h3>
                    <div class="item-quantity">${item.quantity || ''}</div>
                    <div class="item-details">
                        <span class="item-price">${item.price}</span>
                    </div>
                `;
                grid.appendChild(card);
            });
            
            resultsGrid.appendChild(section);
        });
    }
});
