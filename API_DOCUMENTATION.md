# API Documentation - MyChat

This documentation provides details for the API endpoints available in the MyChat application. All endpoints use JSON for communication. Most endpoints require authentication via JWT.

---

## 0. Authentication

MyChat uses JWT (JSON Web Tokens) for authentication. 

### How to use:
1. Log in via `/users/login` to receive an `access_token`.
2. Include this token in the `Authorization` header of all protected requests:
   `Authorization: Bearer <your_access_token>`

---

## 1. User Management (`/users`)

### Create User
- **URL:** `/users/`
- **Method:** `POST`
- **Description:** Registers a new user.
- **Input Format (JSON):**
    ```json
    {
      "name": "string",
      "email": "user@example.com",
      "phone": "string",
      "password": "string",
      "gender": "string (optional)",
      "image": "string (URL, optional)",
      "field_of_interests": ["string", "string"] (optional)
    }
    ```
- **Output Format (JSON):**
    ```json
    {
      "id": "string",
      "name": "string",
      "email": "string",
      "phone": "string",
      "gender": "string or null",
      "image": "string or null",
      "field_of_interests": ["string"],
      "friends": ["string"]
    }
    ```

### User Login
- **URL:** `/users/login`
- **Method:** `POST`
- **Description:** Authenticates a user and returns user details.
- **Input Format (JSON):**
    ```json
    {
      "email": "user@example.com",
      "password": "string"
    }
    ```
- **Output Format (JSON):**
    ```json
    {
      "user": {
        "id": "string",
        "name": "string",
        "email": "string",
        "phone": "string",
        "gender": "string or null",
        "image": "string or null",
        "field_of_interests": ["string"],
        "friends": ["string"]
      },
      "access_token": "string"
    }
    ```

### Get User Details
- **URL:** `/users/{user_id}`
- **Method:** `GET`
- **Description:** Retrieves information for a specific user. Requires authentication.
- **Input:** `user_id` (path parameter)
- **Output Format (JSON):**
    ```json
    {
      "id": "string",
      "name": "string",
      "email": "string",
      "phone": "string",
      "gender": "string or null",
      "image": "string or null",
      "field_of_interests": ["string"],
      "friends": ["string"]
    }
    ```

### Add Friend
- **URL:** `/users/{user_id}/friends/{friend_id}`
- **Method:** `POST`
- **Description:** Adds another user to the user's friend list. Requires authentication.
- **Input:** `user_id` (path parameter), `friend_id` (path parameter)
- **Output Format (JSON):** Confirmation of action.

### Get Friends List
- **URL:** `/users/{user_id}/friends`
- **Method:** `GET`
- **Description:** Retrieves the list of friends for a user. Requires authentication.
- **Input:** `user_id` (path parameter)
- **Output Format (JSON):** List of User objects.

### Get User Groups
- **URL:** `/users/{user_id}/groups`
- **Method:** `GET`
- **Description:** Retrieves all groups a user belongs to. Requires authentication.
- **Input:** `user_id` (path parameter)
- **Output Format (JSON):** List of Group objects.
    ```json
    [
      {
        "id": "string",
        "name": "string",
        "members": [
          {
            "user_id": "string",
            "role": "owner | admin | member"
          }
        ]
      }
    ]
    ```

### Search Users
- **URL:** `/users/search`
- **Method:** `GET`
- **Description:** Searches for users by name or email. Excludes the current user. Requires authentication.
- **Input:** `q` (query parameter, keyword)
- **Output Format (JSON):**
    ```json
    [
      {
        "id": "string",
        "name": "string",
        "email": "string",
        "image": "string or null"
      }
    ]
    ```

---

## 2. Direct Messaging (`/chats`)

### Send Message
- **URL:** `/chats/`
- **Method:** `POST`
- **Description:** Sends a message from one user to another. The message is automatically translated into multiple languages. Requires authentication.
- **Input Format (JSON):**
    ```json
    {
      "sender_id": "string",
      "receiver_id": "string",
      "message": "string"
    }
    ```
- **Output Format (JSON):**
    ```json
    {
      "id": "string",
      "sender_id": "string",
      "receiver_id": "string",
      "message": {
        "bn": "Bangla translation",
        "en": "English translation",
        "ar": "Arabic translation",
        "cn": "Chinese translation",
        "hi": "Hindi translation",
        "es": "Spanish translation",
        "fr": "French translation",
        "de": "German translation",
        "it": "Italian translation",
        "pt": "Portuguese translation",
        "ru": "Russian translation",
        "ja": "Japanese translation",
        "ko": "Korean translation",
        "ur": "Urdu translation"
      },
      "timestamp": "ISO8601 string",
      "status": "sent"
    }
    ```

### Get Chat History
- **URL:** `/chats/{sender_id}/{receiver_id}`
- **Method:** `GET`
- **Description:** Retrieves the message history between two users. Requires authentication.
- **Input:** `sender_id` (path parameter), `receiver_id` (path parameter)
- **Output Format (JSON):**
    ```json
    {
      "messages": [
        {
          "id": "string",
          "sender_id": "string",
          "receiver_id": "string",
          "message": { ... translations ... },
          "timestamp": "ISO8601 string",
          "status": "sent"
        }
      ]
    }
    ```

### Get User Conversations
- **URL:** `/chats/{user_id}`
- **Method:** `GET`
- **Description:** Retrieves a list of recent chat summaries for a given user, including the last message and other user details. Requires authentication.
- **Input:** `user_id` (path parameter)
- **Output Format (JSON):**
    ```json
    [
      {
        "user": {
          "id": "string",
          "name": "string",
          "image": "string or null"
        },
        "last_message": {
          "text": "string",
          "timestamp": "ISO8601 string"
        }
      }
    ]
    ```

---

## 3. Group Chats (`/group_chats`)

### Create Group Chat
- **URL:** `/group_chats/`
- **Method:** `POST`
- **Description:** Creates a new group chat. Requires authentication.
- **Input Format (JSON):**
    ```json
    {
      "name": "string",
      "owner_id": "string",
      "members": ["string"] (list of user_ids)
    }
    ```
- **Output Format (JSON):**
    ```json
    {
      "id": "string",
      "name": "string",
      "members": [
        {
          "user_id": "string",
          "role": "owner"
        },
        {
          "user_id": "string",
          "role": "member"
        }
      ]
    }
    ```

### Add Member to Group
- **URL:** `/group_chats/add_member`
- **Method:** `POST`
- **Description:** Adds a new member to an existing group. Requires authentication.
- **Input Format (JSON):**
    ```json
    {
      "group_id": "string",
      "user_id": "string",
      "member_id": "string",
      "role": "owner" | "admin" | "member"
    }
    ```
- **Output Format (JSON):** Confirmation message.

### Get Group Details
- **URL:** `/group_chats/{group_id}`
- **Method:** `GET`
- **Description:** Retrieves details of a group chat. Requires authentication.
- **Input:** `group_id` (path parameter)
- **Output Format (JSON):**
    ```json
    {
      "id": "string",
      "name": "string",
      "members": [
        {
          "user_id": "string",
          "role": "owner | admin | member"
        }
      ]
    }
    ```

### Send Group Message
- **URL:** `/group_chats/messages`
- **Method:** `POST`
- **Description:** Sends a message to a group chat. Requires authentication.
- **Input Format (JSON):**
    ```json
    {
      "group_id": "string",
      "sender_id": "string",
      "message": "string"
    }
    ```
- **Output Format (JSON):**
    ```json
    {
      "id": "string",
      "sender_id": "string",
      "message": { ... translations ... },
      "timestamp": "ISO8601 string",
      "status": "sent"
    }
    ```

### Get Group Messages
- **URL:** `/group_chats/{group_id}/messages`
- **Method:** `GET`
- **Description:** Retrieves all messages from a group chat. Requires authentication.
- **Input:** `group_id` (path parameter)
- **Output Format (JSON):**
    ```json
    {
      "messages": [
        {
          "id": "string",
          "sender_id": "string",
          "message": { ... translations ... },
          "timestamp": "ISO8601 string",
          "status": "sent"
        }
      ]
    }
    ```

---

## Headers & Requirements

- **Content-Type:** `application/json` must be set for all `POST` requests.
- **Base URL:** (To be determined based on deployment, e.g., `http://localhost:8000`)
