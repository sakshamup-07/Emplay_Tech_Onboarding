  import { Component } from '@angular/core';

  @Component({
    imports: [],
    selector: 'app-data-types',
    styleUrl: './data-types.css',
    templateUrl: './data-types.html',
  })
  export class DataTypes {
    x : string = "Hello world";
    dater : Date = new Date(2026 , 11 , 26 , 14 , 35);
    constructor()
    {
      console.log(this.dater);
    }
    

  }

