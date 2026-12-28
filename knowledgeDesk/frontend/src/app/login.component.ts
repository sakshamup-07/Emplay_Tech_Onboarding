
import {
  Component,
  EventEmitter,
  Output,
  inject
} from '@angular/core';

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
  showPassword = false;

  focusPassword(
    event: Event,
    passwordInput: HTMLInputElement
  ): void {
    event.preventDefault();
    passwordInput.focus();
  }

  togglePasswordVisibility(): void {
    this.showPassword = !this.showPassword;
  }

  submitLogin(): void {

    if (!this.username.trim() || !this.password) {
      this.errorMessage = 'Username and password are required.';
      return;
    }

    this.isLoading = true;
    this.errorMessage = '';

    this.authService.getCsrfToken().subscribe({

      next: () => {

        this.authService.login(
          this.username.trim(),
          this.password
        ).subscribe({

          next: (response) => {
            this.isLoading = false;
            this.loginSuccess.emit(response.username);
          },

          error: (error) => {
            this.isLoading = false;
            this.errorMessage =
              error.error?.error || 'Login failed. Please try again.';
          }

        });

      },

      error: () => {
        this.isLoading = false;
        this.errorMessage =
          'Could not connect to the authentication server.';
      }

    });
  }
}
