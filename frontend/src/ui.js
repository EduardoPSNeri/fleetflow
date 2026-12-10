import { createElement, LayoutDashboard, Truck, UsersRound, Route, Fuel, Wrench, Droplet, FileCheck2,
  ClipboardCheck, ChartNoAxesCombined, Settings2, Search, Bell, PanelLeft, Moon, Sun, LogOut, Plus, ArrowUpRight,
  ChevronRight, Eye, EyeOff, CircleAlert, Wallet, CalendarDays, ArrowRight, Gauge, CarFront, X } from 'lucide';

const icons = { LayoutDashboard, Truck, UsersRound, Route, Fuel, Wrench, Droplet, FileCheck2, ClipboardCheck,
  ChartNoAxesCombined, Settings2, Search, Bell, PanelLeft, Moon, Sun, LogOut, Plus, ArrowUpRight, ChevronRight,
  Eye, EyeOff, CircleAlert, Wallet, CalendarDays, ArrowRight, Gauge, CarFront, X };
export const currency = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
export const heading = (text) => node('h2', { textContent: text });
export const button = (text, action, className = '') =>
  node('button', { textContent: text, onclick: action, className, type: 'button' });

export function node(tag, options = {}, ...children) {
  const element = document.createElement(tag);
  Object.assign(element, options);
  element.append(...children.flat().filter((child) => child != null));
  return element;
}

export function icon(name, size = 19) {
  return createElement(icons[name], { width: size, height: size, 'aria-hidden': 'true', 'stroke-width': 1.7 });
}

export function control(text, glyph, action, className = '', iconOnly = false) {
  const item = button(iconOnly ? '' : text, action, className + ' control');
  item.prepend(icon(glyph));
  if (iconOnly) {
    item.title = text;
    item.setAttribute('aria-label', text);
  }
  return item;
}

export function feedback(text, error = false) {
  const item = node('p', { className: error ? 'message error' : 'message', textContent: text });
  item.setAttribute('role', error ? 'alert' : 'status');
  return item;
}

export function brand() {
  return node('div', { className: 'brand' },
    node('img', { src: '/favicon.svg', alt: '' }),
    node('div', {}, node('strong', { textContent: 'FleetFlow' }), node('small', { textContent: 'FLEET INTELLIGENCE' })));
}

export function statusBadge(text) {
  const variant = ['Ativo', 'Vigente', 'Regular', 'Concluída'].includes(text) ? 'positive'
    : ['Próximo', 'Em andamento', 'Corretiva'].includes(text) ? 'notice'
      : ['Vencido', 'Irregular'].includes(text) ? 'danger' : 'neutral';
  return node('span', { className: 'badge ' + variant, textContent: text });
}

export function modal(label, className = '') {
  const dialog = node('dialog', { className, ariaLabel: label });
  dialog.addEventListener('close', () => dialog.remove(), { once: true });
  document.body.append(dialog);
  return dialog;
}
