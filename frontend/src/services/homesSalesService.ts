import type { HomeSalesResponse } from "@/types/api";


class HomesSalesService {
  // private baseURL = process.env.VUE_APP_API_BASE_URL || 'http://localhost:8000';
  private baseURL = 'http://localhost:8000';

  async getHomesSalesData(
    startDate?: string,
    endDate?: string,
    period: 'daily' | 'weekly' | 'monthly' = 'monthly'
  ): Promise<HomeSalesResponse> {
    try {
      const params = new URLSearchParams();
      
      if (startDate) params.append('start_date', startDate);
      if (endDate) params.append('end_date', endDate);
      params.append('period', period);

      const response = await fetch(`${this.baseURL}/api/homes-sales/?${params}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          // Add authentication header if needed
          // 'Authorization': `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data: HomeSalesResponse = await response.json();
      return data;
    } catch (error) {
      console.error('Error fetching data:', error);
      throw new Error('Failed to fetch sales data');
    }
  }
}

export default new HomesSalesService();