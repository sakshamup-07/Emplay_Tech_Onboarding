import { Component } from '@angular/core';
import { Routes } from '@angular/router';
import path from 'path';
import { DataTypes } from './components/data-types/data-types';
import { DataBinding } from './components/data-binding/data-binding';
import { DirectiveControlFlow } from './components/directive-control-flow/directive-control-flow';


export const routes: Routes = [
    {
    path:'datatypes',
    component:DataTypes
    },
    {
        path:'databinding',
        component:DataBinding
    },
    {
        path:'directive-control-flow',
        component:DirectiveControlFlow
    }

];

