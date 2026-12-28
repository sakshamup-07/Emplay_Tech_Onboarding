import { NgIf } from '@angular/common';
import { Component } from '@angular/core';

@Component({
  imports: [NgIf],
  selector: 'app-directive-control-flow',
  styleUrl: './directive-control-flow.css',
  templateUrl: './directive-control-flow.html',
})
export class DirectiveControlFlow {

var1 : string = "visible"
setvar()
{
  this.var1='visible';
}
setvarhidden()
{
  this.var1="hidden";
}
}
