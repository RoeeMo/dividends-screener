document.addEventListener('DOMContentLoaded', function () {
	// Elements
	const searchTypeSelect = document.getElementById('searchType');
	const tickersInput = document.getElementById('tickersInput');
	const categoryInput = document.getElementById('categoryInput');
	const screenButton = document.getElementById('screenButton');
	const loadingIndicator = document.getElementById('loadingIndicator');
	const resultsSection = document.getElementById('resultsSection');
	const refreshButton = document.getElementById('refreshResults');
	const downloadButton = document.getElementById('downloadResults');
	const resultsBody = document.getElementById('resultsBody');
	const resultsSummary = document.getElementById('resultsSummary');

	// Bootstrap modal instance
	let stockDetailModal = null;

	// Initialize
	initializeApp();

	function initializeApp() {
		// Create Bootstrap modal instance
		stockDetailModal = new bootstrap.Modal(document.getElementById('stockDetailModal'));

		// Set up event listeners
		searchTypeSelect.addEventListener('change', toggleSearchType);
		screenButton.addEventListener('click', screenStocks);
		refreshButton.addEventListener('click', refreshResults);
		downloadButton.addEventListener('click', downloadResultsCsv);

		// Set initial search type visibility
		toggleSearchType();
	}

	function toggleSearchType() {
		const searchType = searchTypeSelect.value;

		if (searchType === 'tickers') {
			tickersInput.classList.remove('d-none');
			categoryInput.classList.add('d-none');
		} else {
			tickersInput.classList.add('d-none');
			categoryInput.classList.remove('d-none');
		}
	}

	function screenStocks() {
		// Get inputs
		const searchType = searchTypeSelect.value;
		const limitInput = document.getElementById('limit').value;

		// Prepare request data
		let requestData = {};

		if (searchType === 'tickers') {
			const tickersValue = document.getElementById('tickers').value.trim();

			if (!tickersValue) {
				showAlert('Please enter at least one ticker symbol.', 'danger');
				return;
			}

			// Split by commas or spaces and convert to uppercase
			const tickers = tickersValue
				.split(/[\s,]+/)
				.map((ticker) => ticker.toUpperCase())
				.filter(Boolean);
			requestData.tickers = tickers;
		} else {
			const categoryValue = document.getElementById('category').value;
			requestData.category = categoryValue;
		}

		// Add limit if provided
		if (limitInput && !isNaN(parseInt(limitInput))) {
			requestData.limit = parseInt(limitInput);
		}

		// Show loading state
		loadingIndicator.classList.remove('d-none');
		resultsSection.classList.add('d-none');
		screenButton.disabled = true;

		// Make API request
		fetch('/api/screen', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
			},
			body: JSON.stringify(requestData),
		})
			.then((response) => {
				if (!response.ok) {
					throw new Error(`HTTP error! Status: ${response.status}`);
				}
				return response.json();
			})
			.then((data) => {
				if (data.status === 'success') {
					displayResults(data.data);
				} else {
					throw new Error(data.message || 'An error occurred while screening stocks.');
				}
			})
			.catch((error) => {
				console.error('Error:', error);
				showAlert(`Error: ${error.message}`, 'danger');
			})
			.finally(() => {
				// Hide loading state
				loadingIndicator.classList.add('d-none');
				screenButton.disabled = false;
			});
	}

	function displayResults(data) {
		// Clear previous results
		resultsBody.innerHTML = '';
		resultsSummary.innerHTML = '';

		// Show results section
		resultsSection.classList.remove('d-none');

		// Display summary
		const summary = data.summary;
		const summaryHTML = `
            <div class="summary-box">
                <div class="row">
                    <div class="col-md-3 col-6">
                        <div class="metric-card">
                            <div class="metric-value">${summary.total}</div>
                            <div class="metric-label">Total Stocks</div>
                        </div>
                    </div>
                    <div class="col-md-3 col-6">
                        <div class="metric-card">
                            <div class="metric-value">${summary.status_counts['Pass Initial Screen'] || 0}</div>
                            <div class="metric-label">Passing Stocks</div>
                        </div>
                    </div>
                    <div class="col-md-3 col-6">
                        <div class="metric-card">
                            <div class="metric-value">${summary.status_counts['Warning'] || 0}</div>
                            <div class="metric-label">Warnings</div>
                        </div>
                    </div>
                    <div class="col-md-3 col-6">
                        <div class="metric-card">
                            <div class="metric-value">${summary.sp500_yield.toFixed(2)}%</div>
                            <div class="metric-label">S&P 500 Yield</div>
                        </div>
                    </div>
                </div>
            </div>
        `;
		resultsSummary.innerHTML = summaryHTML;

		// Display table rows
		data.results.forEach((stock) => {
			const row = document.createElement('tr');

			// Get status class
			let statusClass = '';
			let statusText = stock.status;

			if (stock.status === 'Pass Initial Screen') {
				statusClass = 'status-pass';
			} else if (stock.status === 'Warning') {
				statusClass = 'status-warning';
			} else if (stock.status === 'Fail') {
				statusClass = 'status-fail';
			} else {
				statusClass = 'status-error';
			}

			// Format values
			const price = stock.price ? `$${stock.price.toFixed(2)}` : 'N/A';
			const yield = stock.yield ? `${stock.yield.toFixed(2)}%` : 'N/A';
			const dgr5y = stock.dgr_5y !== undefined && stock.dgr_5y !== null ? `${stock.dgr_5y.toFixed(2)}%` : 'N/A';
			const chowder = stock.chowder_number !== undefined && stock.chowder_number !== null ? stock.chowder_number.toFixed(2) : 'N/A';

			row.innerHTML = `
                <td>${stock.ticker}</td>
                <td>${stock.company || 'Unknown'}</td>
                <td>${price}</td>
                <td>${yield}</td>
                <td>${dgr5y}</td>
                <td>${chowder}</td>
                <td><span class="${statusClass}">${statusText}</span></td>
                <td>
                    <button class="btn btn-sm btn-outline-primary detail-button" data-stock='${JSON.stringify(stock)}'>
                        <i class="fas fa-info-circle"></i>
                    </button>
                </td>
            `;

			// Add detail button click handler
			const detailButton = row.querySelector('.detail-button');
			detailButton.addEventListener('click', function () {
				const stockData = JSON.parse(this.getAttribute('data-stock'));
				showStockDetails(stockData);
			});

			resultsBody.appendChild(row);
		});
	}

	function refreshResults() {
		// Simply re-trigger the screen button click
		screenButton.click();
	}

	function downloadResultsCsv() {
		// Get table data
		const table = document.getElementById('resultsTable');
		if (!table || !table.rows || table.rows.length <= 1) {
			showAlert('No data to export.', 'warning');
			return;
		}

		// Create CSV content
		let csvContent = 'data:text/csv;charset=utf-8,';

		// Add headers (first row)
		const headers = [];
		for (let i = 0; i < table.rows[0].cells.length - 1; i++) {
			// Skip the last column (detail button)
			headers.push(table.rows[0].cells[i].textContent);
		}
		csvContent += headers.join(',') + '\n';

		// Add data rows
		for (let i = 1; i < table.rows.length; i++) {
			const row = table.rows[i];
			const rowData = [];

			// Get cell values, skip the last column (detail button)
			for (let j = 0; j < row.cells.length - 1; j++) {
				let cellText = row.cells[j].textContent.trim();

				// If the cell contains a status, get just the text
				if (j === 6) {
					// Status column
					cellText = row.cells[j].querySelector('span').textContent;
				}

				// Escape commas in the cell text
				if (cellText.includes(',')) {
					cellText = `"${cellText}"`;
				}

				rowData.push(cellText);
			}

			csvContent += rowData.join(',') + '\n';
		}

		// Create download link
		const encodedUri = encodeURI(csvContent);
		const link = document.createElement('a');
		link.setAttribute('href', encodedUri);
		link.setAttribute('download', `dividend_screener_results_${new Date().toISOString().slice(0, 10)}.csv`);
		document.body.appendChild(link);

		// Trigger download and clean up
		link.click();
		document.body.removeChild(link);
	}

	function showStockDetails(stock) {
		// Set modal title
		document.getElementById('modalTitle').textContent = `${stock.ticker} - ${stock.company || 'Unknown'}`;

		// Format reasons list
		const reasonsHtml =
			stock.reasons && stock.reasons.length
				? `<div class="mb-3">
                <h6>Screening Results:</h6>
                <ul class="text-danger">
                    ${stock.reasons.map((reason) => `<li>${reason}</li>`).join('')}
                </ul>
            </div>`
				: '';

		// Format manual checks list
		const manualChecksHtml =
			stock.manual_checks && stock.manual_checks.length
				? `<div class="mb-3">
                <h6>Required Manual Checks:</h6>
                <ul class="text-warning">
                    ${stock.manual_checks.map((check) => `<li>${check}</li>`).join('')}
                </ul>
            </div>`
				: '';

		// Format financial metrics
		const financialsHtml = `
            <div class="mb-3">
                <h6>Financial Metrics:</h6>
                <div class="row">
                    <div class="col-md-6">
                        <table class="table table-sm">
                            <tr>
                                <td>Price:</td>
                                <td>${stock.price ? `$${stock.price.toFixed(2)}` : 'N/A'}</td>
                            </tr>
                            <tr>
                                <td>Dividend Yield:</td>
                                <td>${stock.yield ? `${stock.yield.toFixed(2)}%` : 'N/A'}</td>
                            </tr>
                            <tr>
                                <td>Dividend History:</td>
                                <td>${stock.consecutive_years ? `${stock.consecutive_years} years` : 'N/A'}</td>
                            </tr>
                            <tr>
                                <td>5Y DGR:</td>
                                <td>${stock.dgr_5y !== undefined && stock.dgr_5y !== null ? `${stock.dgr_5y.toFixed(2)}%` : 'N/A'}</td>
                            </tr>
                        </table>
                    </div>
                    <div class="col-md-6">
                        <table class="table table-sm">
                            <tr>
                                <td>Chowder Number:</td>
                                <td>${stock.chowder_number !== undefined && stock.chowder_number !== null ? stock.chowder_number.toFixed(2) : 'N/A'}</td>
                            </tr>
                            <tr>
                                <td>Payout Ratio:</td>
                                <td>${stock.payout_ratio ? `${stock.payout_ratio.toFixed(2)}%` : 'N/A'}</td>
                            </tr>
                            <tr>
                                <td>ROE:</td>
                                <td>${stock.roe !== undefined && stock.roe !== null ? `${stock.roe.toFixed(2)}%` : 'N/A'}</td>
                            </tr>
                            <tr>
                                <td>Debt/Equity:</td>
                                <td>${stock.debt_to_equity !== undefined && stock.debt_to_equity !== null ? stock.debt_to_equity.toFixed(2) : 'N/A'}</td>
                            </tr>
                        </table>
                    </div>
                </div>
            </div>
        `;

		// Set modal content
		document.getElementById('modalBody').innerHTML = `
            <div class="alert ${stock.status === 'Pass Initial Screen' ? 'alert-success' : stock.status === 'Warning' ? 'alert-warning' : stock.status === 'Fail' ? 'alert-danger' : 'alert-info'}">
                Status: ${stock.status}
            </div>
            ${financialsHtml}
            ${reasonsHtml}
            ${manualChecksHtml}
        `;

		// Show modal
		stockDetailModal.show();
	}

	function showAlert(message, type = 'info') {
		// Create alert element
		const alertDiv = document.createElement('div');
		alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
		alertDiv.role = 'alert';
		alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;

		// Insert at the top of the main container
		const mainContainer = document.querySelector('main.container');
		mainContainer.insertBefore(alertDiv, mainContainer.firstChild);

		// Auto-dismiss after 5 seconds
		setTimeout(() => {
			if (alertDiv.parentNode) {
				const bsAlert = new bootstrap.Alert(alertDiv);
				bsAlert.close();
			}
		}, 5000);
	}
});
