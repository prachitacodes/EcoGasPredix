
// ==========================================
// EcoGasPredix - Backend API Service
// ==========================================

const API_BASE_URL = "http://localhost:8000";

const API = {

    getToken() {
        return localStorage.getItem("eco_access_token");
    },

    saveToken(token) {
        localStorage.setItem("eco_access_token", token);
    },

    removeToken() {
        localStorage.removeItem("eco_access_token");
    },

    async request(endpoint, options = {}) {

        const headers = {
            "Content-Type": "application/json",
            ...options.headers
        };

        const token = this.getToken();

        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }

        try {

            const response = await fetch(
                `${API_BASE_URL}${endpoint}`,
                {
                    ...options,
                    headers
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.message || "Something went wrong."
                );
            }

            return result;

        } catch (error) {

            console.error("API Error:", error);

            throw error;
        }
    },

    get(endpoint) {
        return this.request(endpoint, {
            method: "GET"
        });
    },

    post(endpoint, data = {}) {
        return this.request(endpoint, {
            method: "POST",
            body: JSON.stringify(data)
        });
    },

    delete(endpoint) {
        return this.request(endpoint, {
            method: "DELETE"
        });
    }
};
