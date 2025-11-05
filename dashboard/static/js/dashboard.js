// Trading Bot Dashboard JavaScript

// Initialize Socket.IO connection
const socket = io();

// Chart instances
let priceChart = null;
let volatilityChart = null;

// Data storage
const priceHistory = [];
const pnlHistory = [];
const volatilityHistory = [];
const MAX_HISTORY = 100;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    initializeCharts();
    connectWebSocket();
    loadInitialData();
    startPeriodicUpdates();
});

// WebSocket Connection
function connectWebSocket() {
    socket.on('connect', () => {
        console.log('Connected to server');
        updateConnectionStatus(true);
        socket.emit('request_status');
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from server');
        updateConnectionStatus(false);
    });

    socket.on('price_update', (data) => {
        updatePriceDisplay(data);
        updatePositionDisplay(data);
        updateCharts(data);
    });

    socket.on('status_update', (data) => {
        updateFullStatus(data);
    });

    socket.on('error', (error) => {
        console.error('Socket error:', error);
    });
}

// Update connection status indicator
function updateConnectionStatus(connected) {
    const indicator = document.getElementById('connection-indicator');
    const text = document.getElementById('connection-text');

    if (connected) {
        indicator.classList.remove('disconnected');
        indicator.classList.add('connected');
        text.textContent = 'Connected';
    } else {
        indicator.classList.remove('connected');
        indicator.classList.add('disconnected');
        text.textContent = 'Disconnected';
    }
}

// Load initial data
async function loadInitialData() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        updateFullStatus(data);
    } catch (error) {
        console.error('Error loading initial data:', error);
    }
}

// Start periodic API updates
function startPeriodicUpdates() {
    // Update full status every 10 seconds
    setInterval(async () => {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            updateFullStatus(data);
        } catch (error) {
            console.error('Error updating status:', error);
        }
    }, 10000);

    // Update volatility every 30 seconds
    setInterval(async () => {
        try {
            const response = await fetch('/api/volatility');
            const data = await response.json();
            updateVolatilityDisplay(data);
        } catch (error) {
            console.error('Error updating volatility:', error);
        }
    }, 30000);
}

// Update full status display
function updateFullStatus(data) {
    if (data.error) {
        console.error('Status error:', data.error);
        return;
    }

    // Update last update time
    document.getElementById('last-update').textContent = formatTime(new Date(data.timestamp));

    // Update bot status
    const runningBadge = document.getElementById('bot-running');
    if (data.running) {
        runningBadge.textContent = 'Running';
        runningBadge.className = 'badge running';
    } else {
        runningBadge.textContent = 'Stopped';
        runningBadge.className = 'badge stopped';
    }

    // Update emergency banner
    const emergencyBanner = document.getElementById('emergency-banner');
    if (data.emergency_stop) {
        emergencyBanner.classList.remove('hidden');
    } else {
        emergencyBanner.classList.add('hidden');
    }

    // Update basic info
    document.getElementById('bot-symbol').textContent = data.symbol || '-';

    const directionBadge = document.getElementById('bot-direction');
    directionBadge.textContent = data.direction || '-';
    directionBadge.className = `badge ${data.direction}`;

    document.getElementById('bot-leverage').textContent = `${data.configuration.leverage}x`;
    document.getElementById('bot-margin').textContent = data.configuration.margin_type;

    // Update price
    if (data.current_price) {
        document.getElementById('current-price').textContent = formatPrice(data.current_price);
    }

    // Update position
    if (data.position) {
        document.getElementById('position-contracts').textContent = formatNumber(data.position.size_contracts, 4);
        document.getElementById('position-usd').textContent = formatCurrency(data.position.size_usd);
        document.getElementById('entry-price').textContent = data.position.entry_price ? formatPrice(data.position.entry_price) : '-';

        if (data.position.pnl !== null) {
            const pnlElement = document.getElementById('position-pnl');
            const pnlPctElement = document.getElementById('position-pnl-pct');

            pnlElement.textContent = formatCurrency(data.position.pnl);
            pnlPctElement.textContent = formatPercent(data.position.pnl_percentage);

            const pnlClass = data.position.pnl >= 0 ? 'positive' : 'negative';
            pnlElement.className = `value pnl ${pnlClass}`;
            pnlPctElement.className = `value pnl-pct ${pnlClass}`;
        } else {
            document.getElementById('position-pnl').textContent = '-';
            document.getElementById('position-pnl-pct').textContent = '-';
        }
    }

    // Update risk management
    if (data.risk) {
        document.getElementById('daily-loss').textContent = formatCurrency(data.risk.daily_loss);
        document.getElementById('daily-loss-limit').textContent = formatCurrency(data.risk.daily_loss_limit);
        document.getElementById('max-hedge').textContent = formatCurrency(data.risk.max_hedge_limit);

        // Update progress bar
        const lossPercent = (data.risk.daily_loss / data.risk.daily_loss_limit) * 100;
        const progressFill = document.getElementById('daily-loss-progress');
        progressFill.style.width = `${Math.min(lossPercent, 100)}%`;

        if (lossPercent > 75) {
            progressFill.classList.add('danger');
        } else {
            progressFill.classList.remove('danger');
        }

        // Update cooldown status
        const cooldownBadge = document.getElementById('cooldown-status');
        if (data.risk.cooldown_active) {
            cooldownBadge.textContent = `Until ${formatTime(new Date(data.risk.cooldown_until * 1000))}`;
            cooldownBadge.className = 'badge stopped';
        } else {
            cooldownBadge.textContent = 'Inactive';
            cooldownBadge.className = 'badge running';
        }
    }

    // Update hedge levels
    if (data.hedge_levels) {
        updateHedgeLevels(data.hedge_levels, data.current_price);
    }

    // Update configuration
    if (data.configuration) {
        updateConfiguration(data.configuration);
    }

    // Update volatility
    if (data.volatility) {
        updateVolatilityDisplay(data.volatility);
    }
}

// Update price display from WebSocket
function updatePriceDisplay(data) {
    const priceElement = document.getElementById('current-price');
    const currentPrice = parseFloat(priceElement.textContent.replace(/[$,]/g, ''));
    const newPrice = data.price;

    priceElement.textContent = formatPrice(newPrice);

    // Show price change with animation
    const changeElement = document.getElementById('price-change');
    if (currentPrice && newPrice) {
        const change = newPrice - currentPrice;
        const changePercent = (change / currentPrice) * 100;

        if (change !== 0) {
            changeElement.textContent = `${change >= 0 ? '+' : ''}${formatCurrency(change)} (${formatPercent(changePercent)})`;
            changeElement.className = `price-change ${change >= 0 ? 'positive' : 'negative'}`;
        }
    }

    // Update last update time
    document.getElementById('last-update').textContent = formatTime(new Date(data.timestamp));
}

// Update position display from WebSocket
function updatePositionDisplay(data) {
    if (data.position_size !== undefined) {
        document.getElementById('position-contracts').textContent = formatNumber(data.position_size, 4);
    }

    if (data.position_usd !== undefined) {
        document.getElementById('position-usd').textContent = formatCurrency(data.position_usd);
    }

    if (data.entry_price) {
        document.getElementById('entry-price').textContent = formatPrice(data.entry_price);
    }

    if (data.pnl !== null && data.pnl !== undefined) {
        const pnlElement = document.getElementById('position-pnl');
        const pnlPctElement = document.getElementById('position-pnl-pct');

        pnlElement.textContent = formatCurrency(data.pnl);
        pnlPctElement.textContent = formatPercent(data.pnl_percentage);

        const pnlClass = data.pnl >= 0 ? 'positive' : 'negative';
        pnlElement.className = `value pnl ${pnlClass}`;
        pnlPctElement.className = `value pnl-pct ${pnlClass}`;
    }
}

// Update hedge levels display
function updateHedgeLevels(levels, currentPrice) {
    const container = document.getElementById('hedge-levels');
    container.innerHTML = '';

    levels.forEach((level, index) => {
        const distance = level.price - currentPrice;
        const distancePct = (distance / currentPrice) * 100;
        const triggered = Math.abs(distance) < 1 || (distancePct > 0 && level.price <= currentPrice) || (distancePct < 0 && level.price >= currentPrice);

        const levelDiv = document.createElement('div');
        levelDiv.className = `hedge-level ${triggered ? 'triggered' : ''}`;
        levelDiv.innerHTML = `
            <div class="hedge-level-header">
                <span class="hedge-price">${formatPrice(level.price)}</span>
                <span class="hedge-size">${formatCurrency(level.size)}</span>
            </div>
            <div class="hedge-distance">
                ${triggered ? '✅ Triggered' : `📍 ${formatCurrency(Math.abs(distance))} away (${formatPercent(Math.abs(distancePct))})`}
            </div>
        `;
        container.appendChild(levelDiv);
    });
}

// Update configuration display
function updateConfiguration(config) {
    // Timeframes
    const timeframesContainer = document.getElementById('timeframes');
    timeframesContainer.innerHTML = '';

    Object.entries(config.timeframes).forEach(([key, value]) => {
        const item = document.createElement('div');
        item.className = 'config-item';
        item.innerHTML = `
            <span class="label">${formatLabel(key)}</span>
            <span class="value">${value}</span>
        `;
        timeframesContainer.appendChild(item);
    });

    // Thresholds
    const thresholdsContainer = document.getElementById('thresholds');
    thresholdsContainer.innerHTML = '';

    Object.entries(config.thresholds).forEach(([key, value]) => {
        const item = document.createElement('div');
        item.className = 'config-item';
        item.innerHTML = `
            <span class="label">${formatLabel(key)}</span>
            <span class="value">${value}%</span>
        `;
        thresholdsContainer.appendChild(item);
    });
}

// Update volatility display
function updateVolatilityDisplay(data) {
    if (data.current !== undefined) {
        document.getElementById('volatility-current').textContent = formatNumber(data.current, 4);
    }
    if (data.mean !== undefined) {
        document.getElementById('volatility-mean').textContent = formatNumber(data.mean, 4);
    }
    if (data.std !== undefined) {
        document.getElementById('volatility-std').textContent = formatNumber(data.std, 4);
    }

    // Update volatility chart
    if (data.recent_values && volatilityChart) {
        volatilityChart.data.labels = data.recent_values.map((_, i) => i);
        volatilityChart.data.datasets[0].data = data.recent_values;
        volatilityChart.update('none');
    }
}

// Initialize charts
function initializeCharts() {
    const chartConfig = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                labels: {
                    color: '#e4e4e7'
                }
            }
        },
        scales: {
            x: {
                ticks: { color: '#a1a1aa' },
                grid: { color: '#27272a' }
            },
            y: {
                ticks: { color: '#a1a1aa' },
                grid: { color: '#27272a' }
            }
        }
    };

    // Price & P&L Chart
    const priceCtx = document.getElementById('priceChart').getContext('2d');
    priceChart = new Chart(priceCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Price',
                    data: [],
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    yAxisID: 'y',
                    tension: 0.4
                },
                {
                    label: 'P&L',
                    data: [],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    yAxisID: 'y1',
                    tension: 0.4
                }
            ]
        },
        options: {
            ...chartConfig,
            scales: {
                ...chartConfig.scales,
                y1: {
                    type: 'linear',
                    position: 'right',
                    ticks: { color: '#a1a1aa' },
                    grid: { drawOnChartArea: false }
                }
            }
        }
    });

    // Volatility Chart
    const volatilityCtx = document.getElementById('volatilityChart').getContext('2d');
    volatilityChart = new Chart(volatilityCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Volatility',
                data: [],
                borderColor: '#f59e0b',
                backgroundColor: 'rgba(245, 158, 11, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: chartConfig
    });
}

// Update charts with new data
function updateCharts(data) {
    if (!priceChart) return;

    const timestamp = new Date(data.timestamp).toLocaleTimeString();

    // Update price history
    priceHistory.push(data.price);
    pnlHistory.push(data.pnl || 0);

    if (priceHistory.length > MAX_HISTORY) {
        priceHistory.shift();
        pnlHistory.shift();
    }

    // Update chart
    priceChart.data.labels = priceHistory.map((_, i) => i);
    priceChart.data.datasets[0].data = priceHistory;
    priceChart.data.datasets[1].data = pnlHistory;

    // Update with animation
    priceChart.update('none');
}

// Formatting utilities
function formatPrice(value) {
    return `$${parseFloat(value).toLocaleString('en-US', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })}`;
}

function formatCurrency(value) {
    return `$${parseFloat(value).toLocaleString('en-US', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })}`;
}

function formatPercent(value) {
    return `${parseFloat(value).toFixed(2)}%`;
}

function formatNumber(value, decimals = 2) {
    return parseFloat(value).toFixed(decimals);
}

function formatTime(date) {
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
}

function formatLabel(key) {
    return key
        .replace(/_/g, ' ')
        .replace(/\b\w/g, l => l.toUpperCase());
}
