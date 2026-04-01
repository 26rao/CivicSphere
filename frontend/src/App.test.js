import { render, screen } from '@testing-library/react';
import App from './App';

test('renders CivicSphere branding', () => {
  render(<App />);
  const brand = screen.getByTestId('brand');
  expect(brand).toHaveTextContent('CivicSphere');
});
