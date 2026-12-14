document.addEventListener('DOMContentLoaded', () => {
  // DOM Element Selectors
  const searchBtn = document.querySelector('.btn-search');
  const fromInput = document.getElementById('from');
  const budgetInput = document.getElementById('budget');
  const distanceInput = document.getElementById('distance');
  const durationInput = document.getElementById('duration');

  // Handle "Find My Trip" Click Event
  searchBtn.addEventListener('click', (e) => {
    e.preventDefault();
    handleSearch();
  });

  function handleSearch() {
    // 1. Extract values
    const searchParams = {
      from: fromInput.value.trim(),
      budget: parseFloat(budgetInput.value.trim()),
      distance: parseFloat(distanceInput.value.trim()),
      duration: parseInt(durationInput.value.trim(), 10)
    };

    // 2. Validate input fields
    if (!searchParams.from) {
      alert('Please enter a starting location (From).');
      fromInput.focus();
      return;
    }

    if (isNaN(searchParams.budget) || searchParams.budget <= 0) {
      alert('Please enter a valid budget amount.');
      budgetInput.focus();
      return;
    }

    // 3. UI Loading State
    const originalBtnContent = searchBtn.innerHTML;
    searchBtn.disabled = true;
    searchBtn.style.opacity = '0.7';
    searchBtn.innerHTML = `
      <svg class="spinner" width="20" height="20" viewBox="0 0 50 50" style="animation: spin 1s linear infinite;">
        <circle cx="25" cy="25" r="20" fill="none" stroke="currentColor" stroke-width="5" stroke-dasharray="31.4 31.4"></circle>
      </svg>
      Finding Trips...
    `;

    // 4. Simulate API Request / Calculation
    setTimeout(() => {
      // Revert button state
      searchBtn.disabled = false;
      searchBtn.style.opacity = '1';
      searchBtn.innerHTML = originalBtnContent;

      // 5. Output or process results
      console.log('Search Criteria:', searchParams);
      
      // Example action: Scroll to results or render trip cards
      displayMockResults(searchParams);
    }, 1200);
  }

  // Optional: Function to demonstrate rendering or dynamic feedback
  function displayMockResults(params) {
    let resultsContainer = document.getElementById('results-section');

    // Create results section dynamically if it doesn't exist
    if (!resultsContainer) {
      resultsContainer = document.createElement('section');
      resultsContainer.id = 'results-section';
      resultsContainer.style.cssText = `
        width: 100%;
        max-width: 1000px;
        margin-top: 2rem;
        padding: 1.5rem;
        background: #0f1526;
        border: 1px solid #1e293b;
        border-radius: 16px;
        color: #fff;
      `;
      document.querySelector('main').appendChild(resultsContainer);
    }

    resultsContainer.innerHTML = `
      <h3 style="font-size: 1.25rem; margin-bottom: 0.5rem; color: #00d2ff;">
        Top Match for Starting Location: ${escapeHTML(params.from)}
      </h3>
      <p style="color: #94a3b8; font-size: 0.95rem;">
        Budget: ₹${params.budget.toLocaleString()} | Max Distance: ${params.distance || 'Any'} km | Duration: ${params.duration || 'Flexible'} days
      </p>
    `;

    resultsContainer.scrollIntoView({ behavior: 'smooth' });
  }

  // Helper to prevent XSS injection
  function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
      tag => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        "'": '&#39;',
        '"': '&quot;'
      }[tag] || tag)
    );
  }
});

// CSS Keyframes for the spinner icon dynamically injected
const styleSheet = document.createElement('style');
styleSheet.innerText = `
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;
document.head.appendChild(styleSheet);