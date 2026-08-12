import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import PortfolioTag from './PortfolioTag';

const mockProject = {
  id: 'test-id-1',
  techstack: 'Python, TensorFlow, Deep Learning',
  link: 'https://github.com/test/project',
};

describe('PortfolioTag', () => {
  it('displays the project techstack text', () => {
    render(<PortfolioTag project={mockProject} onDelete={() => {}} />);
    expect(screen.getByText(/Python, TensorFlow/i)).toBeInTheDocument();
  });

  it('calls onDelete with the correct project id when delete button is clicked', () => {
    const handleDelete = vi.fn();
    render(<PortfolioTag project={mockProject} onDelete={handleDelete} />);

    const deleteButton = screen.getByText('✕');
    fireEvent.click(deleteButton);

    expect(handleDelete).toHaveBeenCalledWith('test-id-1');
    expect(handleDelete).toHaveBeenCalledTimes(1);
  });

  it('truncates very long techstack text safely without crashing', () => {
    const longProject = {
      ...mockProject,
      techstack: 'A'.repeat(200),
    };
    render(<PortfolioTag project={longProject} onDelete={() => {}} />);
    expect(screen.getByText(/A+/)).toBeInTheDocument();
  });
});