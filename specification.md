# Microblogging Web Application Specifications

## Features
- [x] **Create a user profile**
  - Allow users to register with a username, email, and password.
  - Store user information securely in the database.

- [x] **Post short text updates (limited length)**
  - Allow users to create posts with a character limit (e.g., 280 characters).
  - Store posts in the database with timestamps.

- [x] **View a chronological feed of posts from all users**
  - Display all posts in reverse chronological order (newest first).
  - Include pagination for better performance.

- [x] **Like posts**
  - Allow users to like posts.
  - Track the number of likes for each post.

- [x] **Reply to posts (one level deep)**
  - Allow users to reply to posts.
  - Display replies nested under the original post.

- [x] **Login to user profile**
  - Implement user authentication (login/logout).
  - Securely manage user sessions.

- [x] **View a user’s profile and their posts**
  - Display a user’s profile information.
  - Show all posts created by the user.

## Constraints
- [ ] No private messaging.
- [ ] No retweets/reposts.
- [ ] No follower graph (global feed only).

## Additional Requirements
- [x] **Testing**
  - Write unit tests for all features.
  - Ensure high performance and reliability.

- [x] **Logging**
  - Add logging for key actions (e.g., user login, post creation, etc.).

- [x] **Documentation**
  - Provide clear documentation for setup, usage, and testing.