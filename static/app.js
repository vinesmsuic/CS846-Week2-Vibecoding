// JavaScript to handle API calls and dynamic updates

const API_BASE_URL = "http://127.0.0.1:8000";

// Handle registration form submission
document.getElementById("register-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const username = document.getElementById("username").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    const response = await fetch(`${API_BASE_URL}/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, email, password }),
    });

    if (response.ok) {
        alert("Registration successful! Please log in.");
        showPage(loginPage);
    } else {
        alert("Registration failed.");
    }
});

// Handle authentication token
let authToken = null;

// Handle login form submission
document.getElementById("login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const username = document.getElementById("login-username").value;
    const password = document.getElementById("login-password").value;

    const response = await fetch(`${API_BASE_URL}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
    });

    if (response.ok) {
        const data = await response.json();
        authToken = data.access_token;
        alert("Login successful!");
        showPage(feedPage);
    } else {
        const errorData = await response.json();
        alert(`Login failed: ${errorData.detail || "Unknown error"}`);
    }
});

// Include token in authenticated requests
async function authenticatedFetch(url, options = {}) {
    if (!authToken) {
        alert("You must be logged in to perform this action.");
        return;
    }
    options.headers = { ...options.headers, Authorization: `Bearer ${authToken}` };
    return fetch(url, options);
}

// Handle post creation form submission
document.getElementById("post-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const content = document.getElementById("post-content").value;

    const response = await fetch(`${API_BASE_URL}/posts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content }),
    });

    if (response.ok) {
        alert("Post created successfully!");
        loadFeed();
    } else {
        alert("Failed to create post.");
    }
});

// Update feed to display replies and integrate pagination
async function loadFeed() {
    const response = await authenticatedFetch(`${API_BASE_URL}/feed?page=${currentPage}`);
    const data = await response.json();

    const feed = document.getElementById("feed");
    feed.innerHTML = "";

    data.posts.forEach((post) => {
        const postElement = document.createElement("div");
        postElement.classList.add("card", "mb-3");
        postElement.innerHTML = `
            <div class="card-body">
                <p class="card-text">${post.content}</p>
                <button class="btn btn-sm btn-primary" data-post-id="${post.id}">Like (${post.likes})</button>
                <button class="btn btn-sm btn-secondary" data-post-id="${post.id}">Reply</button>
                <div class="replies">
                    ${post.replies.map(reply => `<p>${reply.content}</p>`).join("")}
                </div>
            </div>
        `;
        feed.appendChild(postElement);
    });

    addFeedEventListeners();
}

// Implement Like and Reply button interactions
function addFeedEventListeners() {
    document.querySelectorAll(".btn-primary").forEach((button) => {
        button.addEventListener("click", async () => {
            const postId = button.getAttribute("data-post-id");
            const response = await authenticatedFetch(`${API_BASE_URL}/like_post`, {
                method: "POST",
                body: JSON.stringify({ post_id: postId }),
            });

            if (response.ok) {
                alert("Post liked successfully!");
                loadFeed();
            } else {
                alert("Failed to like post.");
            }
        });
    });

    document.querySelectorAll(".btn-secondary").forEach((button) => {
        button.addEventListener("click", async () => {
            const postId = button.getAttribute("data-post-id");
            const replyContent = prompt("Enter your reply:");

            if (replyContent) {
                const response = await authenticatedFetch(`${API_BASE_URL}/reply_to_post`, {
                    method: "POST",
                    body: JSON.stringify({ content: replyContent, post_id: postId }),
                });

                if (response.ok) {
                    alert("Reply added successfully!");
                    loadFeed();
                } else {
                    alert("Failed to add reply.");
                }
            }
        });
    });
}

// Implement pagination
let currentPage = 1;

document.getElementById("next-page").addEventListener("click", () => {
    currentPage++;
    loadFeed();
});

document.getElementById("prev-page").addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        loadFeed();
    }
});

// Navigation logic for separate pages
const registerPage = document.getElementById("register-page");
const loginPage = document.getElementById("login-page");
const feedPage = document.getElementById("main-app");
const landingPage = document.getElementById("landing-page");

function showPage(page) {
    landingPage.style.display = "none";
    registerPage.style.display = "none";
    loginPage.style.display = "none";
    feedPage.style.display = "none";

    page.style.display = "block";
}

document.getElementById("go-to-register").addEventListener("click", () => {
    showPage(registerPage);
});

document.getElementById("go-to-login").addEventListener("click", () => {
    showPage(loginPage);
});

// Show main app after login or registration
function showMainApp() {
    landingPage.style.display = "none";
    mainApp.style.display = "block";
    document.getElementById("feed-section").style.display = "block";
}

// Load user profile dynamically
async function loadProfile() {
    const response = await authenticatedFetch(`${API_BASE_URL}/user_profile/1`); // Replace 1 with dynamic user ID
    const data = await response.json();

    document.getElementById("profile-username").textContent = data.username;
    document.getElementById("profile-email").textContent = data.email;

    const userPosts = document.getElementById("user-posts");
    userPosts.innerHTML = "";

    data.posts.forEach((post) => {
        const postElement = document.createElement("div");
        postElement.classList.add("card", "mb-3");
        postElement.innerHTML = `
            <div class="card-body">
                <p class="card-text">${post.content}</p>
            </div>
        `;
        userPosts.appendChild(postElement);
    });
}

// Load feed on page load
loadFeed();