import {api} from './api';export const createOrder=order=>api.post('/orders',order);
