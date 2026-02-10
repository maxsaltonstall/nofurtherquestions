// API Configuration
// Replace this with your actual API Gateway URL after deployment
const API_URL = 'https://8bairja6m2.execute-api.us-east-1.amazonaws.com/Prod/quote';

// DOM Elements
const speakerName = document.getElementById('speaker-name');
const topicName = document.getElementById('topic-name');
const journalistName = document.getElementById('journalist-name');
const periodicalName = document.getElementById('periodical-name');
const newConferenceBtn = document.getElementById('new-conference-btn');
const loadingDiv = document.getElementById('loading');
const errorDiv = document.getElementById('error');
const conferenceDisplay = document.getElementById('press-conference-display');
const errorMessage = document.querySelector('.error-message');

// State management
let isLoading = false;
let conferences = [];  // Pre-fetched conferences
let currentIndex = 0;  // Current conference index
const BATCH_SIZE = 15;  // Number of conferences to fetch at once
const REFETCH_THRESHOLD = 5;  // Fetch more when this many left

// Swipe detection
let touchStartX = 0;
let touchEndX = 0;
const SWIPE_THRESHOLD = 50;  // Minimum distance for a swipe

/**
 * Show loading state
 */
function showLoading() {
    isLoading = true;
    loadingDiv.classList.remove('hidden');
    conferenceDisplay.classList.add('hidden');
    errorDiv.classList.add('hidden');
    newConferenceBtn.disabled = true;
}

/**
 * Hide loading state
 */
function hideLoading() {
    isLoading = false;
    loadingDiv.classList.add('hidden');
    newConferenceBtn.disabled = false;
}

/**
 * Show error state
 */
function showError(message) {
    hideLoading();
    errorMessage.textContent = message;
    errorDiv.classList.remove('hidden');
    conferenceDisplay.classList.add('hidden');
}

/**
 * Show press conference display
 */
function showPressConference(speaker, topic, journalist, periodical) {
    hideLoading();

    // Update all fields
    speakerName.textContent = speaker;
    topicName.textContent = topic;
    journalistName.textContent = journalist;
    periodicalName.textContent = periodical;

    conferenceDisplay.classList.remove('hidden');
    errorDiv.classList.add('hidden');

    // Track successful press conference generation in Datadog RUM
    if (window.DD_RUM) {
        window.DD_RUM.addAction('press_conference_displayed', {
            speaker: speaker,
            topic: topic,
            journalist: journalist,
            periodical: periodical
        });
    }
}

/**
 * Fetch multiple conferences from the API in batch mode
 */
async function fetchConferenceBatch(count = BATCH_SIZE) {
    const startTime = performance.now();

    try {
        const response = await fetch(`${API_URL}?count=${count}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        const endTime = performance.now();
        const duration = endTime - startTime;

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        // Track successful batch fetch in Datadog RUM
        if (window.DD_RUM) {
            window.DD_RUM.addAction('conference_batch_fetched', {
                status: 'success',
                duration_ms: duration,
                count: data.conferences.length,
                requested_count: count
            });
        }

        return data.conferences;

    } catch (error) {
        console.error('Error fetching conference batch:', error);

        const endTime = performance.now();
        const duration = endTime - startTime;

        // Track error in Datadog RUM
        if (window.DD_RUM) {
            window.DD_RUM.addError(error, {
                error_type: 'conference_batch_fetch_failed',
                duration_ms: duration
            });
        }

        throw error;
    }
}

/**
 * Load more conferences in the background if running low
 */
async function ensureConferencesAvailable() {
    const remaining = conferences.length - currentIndex;

    if (remaining <= REFETCH_THRESHOLD && !isLoading) {
        isLoading = true;
        try {
            const newBatch = await fetchConferenceBatch();
            conferences.push(...newBatch);

            // Track refetch in Datadog RUM
            if (window.DD_RUM) {
                window.DD_RUM.addAction('conferences_refetched', {
                    new_count: newBatch.length,
                    total_available: conferences.length - currentIndex
                });
            }
        } catch (error) {
            console.error('Background fetch failed:', error);
            // Don't show error to user, just log it
        } finally {
            isLoading = false;
        }
    }
}

/**
 * Display the current conference from the pre-fetched list
 */
function showCurrentConference() {
    if (currentIndex >= conferences.length) {
        // Out of conferences, need to fetch
        loadPressConference();
        return;
    }

    const conference = conferences[currentIndex];

    showPressConference(
        conference.speaker.name,
        conference.topic.name,
        conference.journalist.name,
        conference.periodical.name
    );

    // Pre-fetch more in background if needed
    ensureConferencesAvailable();
}

/**
 * Move to the next conference
 */
function nextConference() {
    if (conferences.length === 0) {
        loadPressConference();
        return;
    }

    currentIndex++;

    if (currentIndex >= conferences.length) {
        // Reached the end, fetch more
        loadPressConference();
    } else {
        showCurrentConference();
    }

    // Track navigation in Datadog RUM
    if (window.DD_RUM) {
        window.DD_RUM.addAction('next_conference', {
            index: currentIndex,
            available: conferences.length - currentIndex
        });
    }
}

/**
 * Fetch and display press conferences (batch mode)
 */
async function loadPressConference() {
    // Check if API URL is configured
    if (API_URL === 'YOUR_API_GATEWAY_URL_HERE') {
        showError('API URL not configured. Please update app.js with your API Gateway URL.');
        return;
    }

    if (isLoading) return;

    showLoading();

    try {
        const newBatch = await fetchConferenceBatch();

        // Add to our conference queue
        conferences.push(...newBatch);

        // Show the current conference
        showCurrentConference();

    } catch (error) {
        console.error('Error fetching press conference:', error);

        if (error.message.includes('Failed to fetch')) {
            showError('Unable to connect to the server. Please check your internet connection and try again.');
        } else {
            showError(`Failed to generate press conference: ${error.message}`);
        }
    }
}

/**
 * Handle swipe gestures
 */
function handleSwipe() {
    const swipeDistance = touchEndX - touchStartX;

    if (Math.abs(swipeDistance) > SWIPE_THRESHOLD) {
        // Swiped left or right - go to next conference
        nextConference();

        // Track swipe in Datadog RUM
        if (window.DD_RUM) {
            window.DD_RUM.addAction('swipe_gesture', {
                direction: swipeDistance > 0 ? 'right' : 'left',
                distance: Math.abs(swipeDistance)
            });
        }
    }
}

/**
 * Initialize swipe detection on conference display
 */
function initSwipeDetection() {
    let swipeDetected = false;

    conferenceDisplay.addEventListener('touchstart', (e) => {
        touchStartX = e.changedTouches[0].screenX;
        swipeDetected = false;
    }, { passive: true });

    conferenceDisplay.addEventListener('touchmove', (e) => {
        // If user is swiping, mark it
        const currentX = e.changedTouches[0].screenX;
        if (Math.abs(currentX - touchStartX) > 10) {
            swipeDetected = true;
        }
    }, { passive: true });

    conferenceDisplay.addEventListener('touchend', (e) => {
        touchEndX = e.changedTouches[0].screenX;

        if (swipeDetected) {
            handleSwipe();
        } else {
            // It was a tap, not a swipe - advance to next
            nextConference();

            if (window.DD_RUM) {
                window.DD_RUM.addAction('tap_to_next', {
                    index: currentIndex
                });
            }
        }
    }, { passive: true });

    // Add visual feedback for interactivity
    conferenceDisplay.style.cursor = 'pointer';
}

// Load a press conference when the page loads (only if API is configured)
window.addEventListener('DOMContentLoaded', () => {
    // Track page load in Datadog RUM
    if (window.DD_RUM) {
        window.DD_RUM.addAction('page_loaded', {
            api_configured: API_URL !== 'YOUR_API_GATEWAY_URL_HERE'
        });
    }

    // Initialize swipe detection
    initSwipeDetection();

    if (API_URL !== 'YOUR_API_GATEWAY_URL_HERE') {
        loadPressConference();
    }
});

// Update button to use nextConference instead of loadPressConference
newConferenceBtn.addEventListener('click', () => {
    nextConference();
});

// Allow Enter key to load new press conference when button is focused
newConferenceBtn.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        nextConference();
    }
});
