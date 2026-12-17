
import { Component, EventEmitter, Output, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AuthService } from './auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './login.component.html',
  styleUrl: './login.component.css'
})
export class LoginComponent {

  private authService = inject(AuthService);

  @Output() loginSuccess = new EventEmitter<string>();

  username = '';
  password = '';
  errorMessage = '';
  isLoading = false;

  submitLogin(): void {

    console.log('[DEBUG] submitLogin() called');

    if (!this.username.trim() || !this.password) {
      console.log('[DEBUG] Missing username or password');
      this.errorMessage = 'Username and password are required.';
      return;
    }

    this.isLoading = true;
    this.errorMessage = '';

    console.log('[DEBUG] Requesting CSRF token');

    this.authService.getCsrfToken().subscribe({

      next: () => {

        console.log('[DEBUG] CSRF token received. Sending login request');

        this.authService.login(
          this.username.trim(),
          this.password
        ).subscribe({

          next: (response) => {
            console.log('[DEBUG] Login successful:', response.username);

            this.isLoading = false;
            this.loginSuccess.emit(response.username);
          },

          error: (error) => {
            console.log('[DEBUG] Login request failed:', error.status);

            this.isLoading = false;
            this.errorMessage =
              error.error?.error || 'Login failed. Please try again.';
          }

        });

      },

      error: (error) => {
        console.log('[DEBUG] CSRF request failed:', error.status);

        this.isLoading = false;
        this.errorMessage = 'Could not connect to the authentication server.';
      }

    });
  }
}
