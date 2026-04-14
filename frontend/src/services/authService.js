/**
 * authService — Issue 2 Fix
 *
 * Key changes:
 *  - Catches axios errors and reads error.response.data.detail
 *  - Shows specific backend messages ("Email already registered", "Invalid email or password")
 *  - Falls back to a generic message only when backend provides no detail
 */
import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function extractDetail(error) {
  return error?.response?.data?.detail || "Something went wrong. Please try again.";
}

export async function register({ name, email, password }) {
  try {
    const { data } = await axios.post(`${API_URL}/register`, { name, email, password });
    return { success: true, data };
  } catch (error) {
    // ← FIX: surface backend detail directly (e.g. "Email already registered")
    return { success: false, message: extractDetail(error) };
  }
}

export async function login({ email, password }) {
  try {
    const { data } = await axios.post(`${API_URL}/login`, { email, password });
    return { success: true, data };
  } catch (error) {
    // ← FIX: surface backend detail directly (e.g. "Invalid email or password")
    return { success: false, message: extractDetail(error) };
  }
}

export async function getMe(token) {
  try {
    const { data } = await axios.get(`${API_URL}/me`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    return { success: true, data };
  } catch (error) {
    return { success: false, message: extractDetail(error) };
  }
}

export const authService = {
  register,
  login,
  getMe,
};
