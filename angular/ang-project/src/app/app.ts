import { Component, signal } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';
import { DataTypes } from './components/data-types/data-types';
import { DataBinding } from './components/data-binding/data-binding';

@Component({
  imports: [RouterOutlet , DataTypes , DataBinding , RouterOutlet , RouterLink],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  protected readonly title = signal('ang-project');
  dater :Date = new Date(2026 , 11 , 22 , 12 , 33);
  printer():void
  {
    console.log(this.dater);
  }
  obj={
    name :"harish",
    age : 11
  }

  constructor()
  {
    console.log(this.obj)
  }
 
}
