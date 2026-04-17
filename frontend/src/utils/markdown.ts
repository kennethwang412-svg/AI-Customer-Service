function escapeHtml(value: string) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function renderInlineMarkdown(value: string) {
  return escapeHtml(value)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em>$1</em>')
    .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>')
}

export function renderMarkdownToHtml(markdown: string) {
  const lines = markdown.replace(/\r\n/g, '\n').split('\n')
  const blocks: string[] = []
  let inUnorderedList = false
  let inOrderedList = false

  function closeLists() {
    if (inUnorderedList) {
      blocks.push('</ul>')
      inUnorderedList = false
    }
    if (inOrderedList) {
      blocks.push('</ol>')
      inOrderedList = false
    }
  }

  for (const rawLine of lines) {
    const line = rawLine.trim()
    if (!line) {
      closeLists()
      continue
    }

    const headingMatch = line.match(/^(#{1,3})\s+(.+)$/)
    if (headingMatch) {
      closeLists()
      const level = headingMatch[1].length
      blocks.push(`<h${level}>${renderInlineMarkdown(headingMatch[2])}</h${level}>`)
      continue
    }

    const unorderedMatch = line.match(/^[-*]\s+(.+)$/)
    if (unorderedMatch) {
      if (inOrderedList) {
        blocks.push('</ol>')
        inOrderedList = false
      }
      if (!inUnorderedList) {
        blocks.push('<ul>')
        inUnorderedList = true
      }
      blocks.push(`<li>${renderInlineMarkdown(unorderedMatch[1])}</li>`)
      continue
    }

    const orderedMatch = line.match(/^\d+\.\s+(.+)$/)
    if (orderedMatch) {
      if (inUnorderedList) {
        blocks.push('</ul>')
        inUnorderedList = false
      }
      if (!inOrderedList) {
        blocks.push('<ol>')
        inOrderedList = true
      }
      blocks.push(`<li>${renderInlineMarkdown(orderedMatch[1])}</li>`)
      continue
    }

    closeLists()
    blocks.push(`<p>${renderInlineMarkdown(line)}</p>`)
  }

  closeLists()
  return blocks.join('')
}
