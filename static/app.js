// Configuration
const API_ENDPOINT = "/api/events";
const POLL_INTERVAL = 15 * 1000; // 15 seconds
const MAX_DISPLAY_EVENTS = 20;

class EventPoller {
  constructor() {
    this.events = [];
    this.lastUpdateTime = null;
    this.isConnected = false;
    this.pollInterval = null;
  }

  /**
   * Format a date object into readable format
   * Format: "1st April 2021 - 9:30 PM UTC"
   */
  formatDate(dateString) {
    try {
      const date = new Date(dateString);

      // Handle both ISO format and string formats
      if (isNaN(date.getTime())) {
        return "Invalid date";
      }

      const options = {
        year: "numeric",
        month: "long",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        timeZone: "UTC",
      };

      const formatter = new Intl.DateTimeFormat("en-US", options);
      const parts = formatter.formatToParts(date);

      const dayNum = parseInt(parts.find((p) => p.type === "day").value);
      const month = parts.find((p) => p.type === "month").value;
      const year = parts.find((p) => p.type === "year").value;
      const hour = parts.find((p) => p.type === "hour").value;
      const minute = parts.find((p) => p.type === "minute").value;
      const second = parts.find((p) => p.type === "second").value;

      // Get ordinal suffix
      const ordinal = this.getOrdinal(dayNum);

      // Determine AM/PM
      const hourNum = parseInt(hour);
      const ampm = hourNum >= 12 ? "PM" : "AM";
      const displayHour = hourNum % 12 || 12;

      return `${dayNum}${ordinal} ${month} ${year} - ${displayHour}:${minute}:${second} ${ampm} UTC`;
    } catch (error) {
      console.error("Date formatting error:", error);
      return "Unknown date";
    }
  }

  /**
   * Get ordinal suffix for day (st, nd, rd, th)
   */
  getOrdinal(num) {
    if (num > 3 && num < 21) return "th";
    switch (num % 10) {
      case 1:
        return "st";
      case 2:
        return "nd";
      case 3:
        return "rd";
      default:
        return "th";
    }
  }

  /**
   * Format current time for display
   */
  formatCurrentTime() {
    const now = new Date();
    const hours = String(now.getHours()).padStart(2, "0");
    const minutes = String(now.getMinutes()).padStart(2, "0");
    const ampm = now.getHours() >= 12 ? "PM" : "AM";
    return `${hours}:${minutes} ${ampm}`;
  }

  /**
   * Create HTML for a single event card
   */
  createEventCard(event) {
    let message = "";
    let badgeClass = "";

    switch (event.action) {
      case "PUSH":
        message = `<strong>${event.author}</strong> pushed to <span class="branch-tag">${event.to_branch}</span>`;
        badgeClass = "badge-push";
        break;

      case "PULL_REQUEST":
        message = `<strong>${event.author}</strong> submitted a pull request from <span class="branch-tag">${event.from_branch}</span> to <span class="branch-tag">${event.to_branch}</span>`;
        badgeClass = "badge-pull-request";
        break;

      case "MERGE":
        message = `<strong>${event.author}</strong> merged branch <span class="branch-tag">${event.from_branch}</span> to <span class="branch-tag">${event.to_branch}</span>`;
        badgeClass = "badge-merge";
        break;

      default:
        message = `Unknown action: ${event.action}`;
        badgeClass = "badge-push";
    }

    const formattedDate = this.formatDate(event.timestamp);
    const actionLabel =
      event.action === "PULL_REQUEST" ? "Pull Request" : event.action;

    const card = document.createElement("div");
    card.className = "event-card";
    card.innerHTML = `
            <div class="event-badge ${badgeClass}">${actionLabel}</div>
            <div class="event-message">${message} on ${formattedDate}</div>
            <div class="event-details">
                <div class="event-detail">
                    <span class="event-detail-label">ID:</span>
                    <span class="event-detail-value">${event.request_id.substring(0, 8)}...</span>
                </div>
                <div class="event-detail">
                    <span class="event-detail-label">Author:</span>
                    <span class="event-detail-value">${event.author}</span>
                </div>
            </div>
        `;

    return card;
  }

  /**
   * Fetch events from API and update UI
   */
  async fetchEvents() {
    try {
      const response = await fetch(API_ENDPOINT);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (data.status === "success") {
        this.events = data.events || [];
        this.isConnected = true;
        this.lastUpdateTime = new Date();
        this.updateUI();
        this.setConnectionStatus("connected");
      } else {
        throw new Error(data.message || "Unknown API error");
      }
    } catch (error) {
      console.error("Error fetching events:", error);
      this.isConnected = false;
      this.setConnectionStatus("error");
      this.showErrorState();
    }
  }

  /**
   * Update the UI with current events
   */
  updateUI() {
    const container = document.getElementById("eventsContainer");

    if (this.events.length === 0) {
      container.innerHTML = `
                <div class="empty-state">
                    <p>📭 No events yet</p>
                    <p>GitHub webhook events will appear here when pushed.</p>
                </div>
            `;
    } else {
      container.innerHTML = "";
      const eventsToDisplay = this.events.slice(0, MAX_DISPLAY_EVENTS);

      eventsToDisplay.forEach((event) => {
        const card = this.createEventCard(event);
        container.appendChild(card);
      });

      if (this.events.length > MAX_DISPLAY_EVENTS) {
        const moreInfo = document.createElement("div");
        moreInfo.style.textAlign = "center";
        moreInfo.style.color = "var(--text-secondary)";
        moreInfo.style.padding = "1rem";
        moreInfo.innerHTML = `<p>... and ${this.events.length - MAX_DISPLAY_EVENTS} more events</p>`;
        container.appendChild(moreInfo);
      }
    }

    // Update stats
    document.getElementById("eventCount").textContent = this.events.length;

    if (this.lastUpdateTime) {
      document.getElementById("lastUpdate").textContent =
        this.formatCurrentTime();
    }

    document.getElementById("syncTime").textContent = this.formatCurrentTime();
  }

  /**
   * Show error state in UI
   */
  showErrorState() {
    const container = document.getElementById("eventsContainer");
    container.innerHTML = `
            <div class="empty-state">
                <p>⚠️ Unable to connect</p>
                <p>Connection to server failed. Retrying...</p>
            </div>
        `;
  }

  /**
   * Update connection status indicator
   */
  setConnectionStatus(status) {
    const statusElement = document.getElementById("connectionStatus");
    const statusDot = statusElement.querySelector(".status-dot");
    const statusLabel = statusElement.querySelector(".status-label");

    statusDot.className = "status-dot";

    if (status === "connected") {
      statusDot.classList.add("connected");
      statusLabel.textContent = "Connected";
    } else if (status === "connecting") {
      statusDot.classList.add("connecting");
      statusLabel.textContent = "Connecting...";
    } else if (status === "error") {
      statusDot.classList.add("error");
      statusLabel.textContent = "Disconnected";
    }
  }

  /**
   * Start polling for events
   */
  start() {
    this.setConnectionStatus("connecting");

    // Fetch immediately
    this.fetchEvents();

    // Set up interval
    this.pollInterval = setInterval(() => {
      this.fetchEvents();
    }, POLL_INTERVAL);

    console.log(`Event polling started. Interval: ${POLL_INTERVAL}ms`);
  }

  /**
   * Stop polling for events
   */
  stop() {
    if (this.pollInterval) {
      clearInterval(this.pollInterval);
      this.pollInterval = null;
      console.log("Event polling stopped");
    }
  }
}

// Initialize and start polling when DOM is ready
document.addEventListener("DOMContentLoaded", () => {
  const poller = new EventPoller();
  poller.start();

  // Stop polling when user leaves the page
  window.addEventListener("beforeunload", () => {
    poller.stop();
  });
});
