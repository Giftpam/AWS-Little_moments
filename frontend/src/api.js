const API_URL = "http://127.0.0.1:8000";

// Temporary ID for our MVP demo.
// Later, authentication will provide the real user ID.
const DEMO_CREATOR_ID = "demo-user-001";

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : JSON.stringify(data.detail || "Something went wrong.")
    );
  }

  return data;
}

export function createCapsule(form) {
  return request("/capsules", {
    method: "POST",
    body: JSON.stringify({
      creator_id: DEMO_CREATOR_ID,
      name: form.name,
      description: form.description,
      start_date: new Date(form.start_date).toISOString(),
      end_date: new Date(form.end_date).toISOString(),
      cover_image: "",
    }),
  });
}

// The backend expects {"memories": [{"caption": "..."}, ...]}.
export function generateWrap(capsuleId, memories) {
  return request(`/capsules/${capsuleId}/wrap`, {
    method: "POST",
    body: JSON.stringify({ memories }),
  });
}