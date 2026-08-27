/**
 * KlinikBulut - API İstemcisi
 * Fetch API etrafında dönen, JWT token yönetimini otomatik yapan yardımcı fonksiyon.
 */

const API_BASE_URL = "http://localhost:8001";

interface IstekSecenekleri extends RequestInit {
  data?: any;
  params?: Record<string, string>;
  authGerekliMi?: boolean;
}

export async function apiIstegi<T = any>(
  endpoint: string,
  secenekler: IstekSecenekleri = {}
): Promise<T> {
  const { data, params, authGerekliMi = true, ...customSecenekler } = secenekler;

  const url = new URL(`${API_BASE_URL}${endpoint}`);
  
  if (params) {
    Object.keys(params).forEach(key => {
      if (params[key] !== undefined && params[key] !== null) {
        url.searchParams.append(key, params[key]);
      }
    });
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(customSecenekler.headers as Record<string, string>),
  };

  if (authGerekliMi) {
    const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  }

  const config: RequestInit = {
    ...customSecenekler,
    headers,
  };

  if (data) {
    // URLSearchParams for OAuth2 form data
    if (data instanceof URLSearchParams) {
      config.body = data;
      delete (config.headers as Record<string, string>)["Content-Type"];
    } else {
      config.body = JSON.stringify(data);
    }
  }

  try {
    const response = await fetch(url.toString(), config);
    
    // 204 No Content
    if (response.status === 204) {
      return {} as T;
    }

    const responseData = await response.json();

    if (!response.ok) {
      if (response.status === 401 && typeof window !== "undefined") {
        // Token süresi dolmuş veya geçersiz
        localStorage.removeItem("token");
        window.location.href = "/login";
      }
      throw new Error(responseData.detail || responseData.message || "Bir hata oluştu");
    }

    return responseData as T;
  } catch (error: any) {
    console.error("API Hatası:", error);
    throw error;
  }
}
