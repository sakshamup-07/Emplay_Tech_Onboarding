
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

interface LoginResponse {
  message: string;
  user_id: number;
  username: string;
}

interface UserResponse {
  user_id: number;
  username: string;
}

@Injectable({
  providedIn: 'root'
})
export class AuthService {

  private http = inject(HttpClient);

  getCsrfToken(): Observable<{ csrfToken: string }> {
    return this.http.get<{ csrfToken: string }>('/api/auth/csrf/');
  }

  login(username: string, password: string): Observable<LoginResponse> {

    return this.http.post<LoginResponse>(
      '/api/auth/login/',
      {
        username,
        password
      }
    );
  }

  getCurrentUser(): Observable<UserResponse> {
    return this.http.get<UserResponse>('/api/auth/me/');
  }

  logout(): Observable<{ message: string }> {
    return this.http.post<{ message: string }>(
      '/api/auth/logout/',
      {}
    );
  }
}
