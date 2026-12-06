import javax.swing.*;
import javax.swing.table.AbstractTableModel;
import javax.swing.table.DefaultTableCellRenderer;
import javax.swing.table.TableRowSorter;
import java.awt.*;
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;

/**
 * Library Management System - core Java (Swing + java.io / java.nio.file).
 * Data is stored permanently in books.csv; no database is needed.
 */
public class LibraryManagementSystem extends JFrame {

    private static final String FILE_NAME = "books.csv";
    private static final int LOAN_DAYS = 14;
    private static final String[] COLUMNS =
            {"Book ID", "Title", "Author", "Category", "Status", "Issued To", "Issue Date"};

    private final List<Book> books = new ArrayList<>();
    private final BookTableModel model = new BookTableModel();
    private final JTable table = new JTable(model);
    private final TableRowSorter<BookTableModel> sorter = new TableRowSorter<>(model);

    private final JTextField idField = new JTextField(7);
    private final JTextField titleField = new JTextField(14);
    private final JTextField authorField = new JTextField(12);
    private final JComboBox<String> categoryBox = new JComboBox<>(
            new String[]{"Programming", "Science", "Fiction", "History", "Reference"});
    private final JComboBox<String> filterBox =
            new JComboBox<>(new String[]{"All", "Available", "Issued"});
    private final JTextField searchField = new JTextField(16);
    private final JLabel summaryLabel = new JLabel();

    public LibraryManagementSystem() {
        super("Library Management System");
        loadFromFile();

        // ---- Input form (top) ----
        JPanel inputBar = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 8));
        inputBar.add(new JLabel("Book ID:"));
        inputBar.add(idField);
        inputBar.add(new JLabel("Title:"));
        inputBar.add(titleField);
        inputBar.add(new JLabel("Author:"));
        inputBar.add(authorField);
        inputBar.add(new JLabel("Category:"));
        inputBar.add(categoryBox);
        JButton addBtn = new JButton("Add Book");
        inputBar.add(addBtn);

        // ---- Table (centre) ----
        table.setRowSorter(sorter);
        table.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        table.setRowHeight(24);
        table.getColumnModel().getColumn(1).setPreferredWidth(200);
        table.getColumnModel().getColumn(2).setPreferredWidth(140);
        // Highlight overdue rows in red
        table.setDefaultRenderer(Object.class, new DefaultTableCellRenderer() {
            @Override
            public Component getTableCellRendererComponent(JTable t, Object value,
                    boolean isSelected, boolean hasFocus, int row, int col) {
                Component c = super.getTableCellRendererComponent(
                        t, value, isSelected, hasFocus, row, col);
                Book b = books.get(t.convertRowIndexToModel(row));
                if (!isSelected) {
                    c.setForeground(isOverdue(b) ? Color.RED : Color.BLACK);
                }
                return c;
            }
        });

        // ---- Action bar (bottom) ----
        JButton issueBtn = new JButton("Issue Book");
        JButton returnBtn = new JButton("Return Book");
        JButton deleteBtn = new JButton("Delete Book");
        JPanel actionBar = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 6));
        actionBar.add(new JLabel("Status:"));
        actionBar.add(filterBox);
        actionBar.add(new JLabel("Search:"));
        actionBar.add(searchField);
        actionBar.add(issueBtn);
        actionBar.add(returnBtn);
        actionBar.add(deleteBtn);

        JPanel summaryBar = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 4));
        summaryBar.add(summaryLabel);

        JPanel bottom = new JPanel(new BorderLayout());
        bottom.add(actionBar, BorderLayout.NORTH);
        bottom.add(summaryBar, BorderLayout.SOUTH);

        add(inputBar, BorderLayout.NORTH);
        add(new JScrollPane(table), BorderLayout.CENTER);
        add(bottom, BorderLayout.SOUTH);

        // ---- Events ----
        addBtn.addActionListener(e -> addBook());
        issueBtn.addActionListener(e -> issueBook());
        returnBtn.addActionListener(e -> returnBook());
        deleteBtn.addActionListener(e -> deleteBook());
        filterBox.addActionListener(e -> applyFilter());
        searchField.getDocument().addDocumentListener(new javax.swing.event.DocumentListener() {
            public void insertUpdate(javax.swing.event.DocumentEvent e)  { applyFilter(); }
            public void removeUpdate(javax.swing.event.DocumentEvent e)  { applyFilter(); }
            public void changedUpdate(javax.swing.event.DocumentEvent e) { applyFilter(); }
        });

        updateSummary();
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setSize(1000, 520);
        setLocationRelativeTo(null);
    }

    // ================= Button actions =================

    private void addBook() {
        String id = idField.getText().trim();
        String title = titleField.getText().trim();
        String author = authorField.getText().trim();

        if (id.isEmpty() || title.isEmpty() || author.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                    "Book ID, Title and Author are required.", "Error",
                    JOptionPane.ERROR_MESSAGE);
            return;
        }
        if (idExists(id)) {
            JOptionPane.showMessageDialog(this,
                    "A book with ID " + id + " already exists.", "Warning",
                    JOptionPane.WARNING_MESSAGE);
            return;
        }
        Book book = new Book(id, title, author,
                (String) categoryBox.getSelectedItem(), "Available", "-", "-");
        books.add(book);
        appendToFile(book);
        model.fireTableDataChanged();
        updateSummary();
        idField.setText("");
        titleField.setText("");
        authorField.setText("");
    }

    private void issueBook() {
        Book selected = getSelectedBook();
        if (selected == null) {
            warn("Select a book first.");
            return;
        }
        if (selected.getStatus().equals("Issued")) {
            warn("This book is already issued to " + selected.getIssuedTo() + ".");
            return;
        }
        String member = JOptionPane.showInputDialog(this,
                "Member name:", "Issue \"" + selected.getTitle() + "\"",
                JOptionPane.QUESTION_MESSAGE);
        if (member != null && !member.trim().isEmpty()) {
            selected.issue(member.trim(), LocalDate.now().toString());
            saveAllToFile();
            model.fireTableDataChanged();
            updateSummary();
        }
    }

    private void returnBook() {
        Book selected = getSelectedBook();
        if (selected == null) {
            warn("Select a book first.");
            return;
        }
        if (selected.getStatus().equals("Available")) {
            warn("This book is not issued.");
            return;
        }
        selected.giveBack();
        saveAllToFile();
        model.fireTableDataChanged();
        updateSummary();
    }

    private void deleteBook() {
        Book selected = getSelectedBook();
        if (selected == null) {
            warn("Select a book to delete.");
            return;
        }
        int choice = JOptionPane.showConfirmDialog(this,
                "Delete \"" + selected.getTitle() + "\"?", "Confirm",
                JOptionPane.YES_NO_OPTION);
        if (choice == JOptionPane.YES_OPTION) {
            books.remove(selected);
            saveAllToFile();
            model.fireTableDataChanged();
            updateSummary();
        }
    }

    // ================= Helpers =================

    private Book getSelectedBook() {
        int viewRow = table.getSelectedRow();
        if (viewRow < 0) return null;
        return books.get(table.convertRowIndexToModel(viewRow));
    }

    private void warn(String msg) {
        JOptionPane.showMessageDialog(this, msg, "Warning", JOptionPane.WARNING_MESSAGE);
    }

    // Combine the status filter and the search text (file is not changed)
    private void applyFilter() {
        final String status = (String) filterBox.getSelectedItem();
        final String text = searchField.getText().trim().toLowerCase();
        sorter.setRowFilter(new RowFilter<BookTableModel, Integer>() {
            @Override
            public boolean include(Entry<? extends BookTableModel, ? extends Integer> entry) {
                Book b = books.get(entry.getIdentifier());
                boolean statusOk = status.equals("All") || b.getStatus().equals(status);
                boolean textOk = text.isEmpty()
                        || b.getTitle().toLowerCase().contains(text)
                        || b.getAuthor().toLowerCase().contains(text)
                        || b.getBookId().toLowerCase().contains(text);
                return statusOk && textOk;
            }
        });
    }

    private boolean idExists(String id) {
        for (Book b : books) {
            if (b.getBookId().equalsIgnoreCase(id)) return true;
        }
        return false;
    }

    private boolean isOverdue(Book b) {
        if (!b.getStatus().equals("Issued")) return false;
        try {
            long days = ChronoUnit.DAYS.between(LocalDate.parse(b.getIssueDate()),
                    LocalDate.now());
            return days > LOAN_DAYS;
        } catch (Exception ex) {
            return false;
        }
    }

    // Update counts and show a red alert when any book is overdue
    private void updateSummary() {
        int total = books.size();
        int issued = 0;
        int overdue = 0;
        for (Book b : books) {
            if (b.getStatus().equals("Issued")) issued++;
            if (isOverdue(b)) overdue++;
        }
        if (overdue > 0) {
            summaryLabel.setText(String.format(
                    "Total: %d | Available: %d | Issued: %d | [ALERT: %d book(s) overdue > %d days!]",
                    total, total - issued, issued, overdue, LOAN_DAYS));
            summaryLabel.setForeground(Color.RED);
        } else {
            summaryLabel.setText(String.format(
                    "Total: %d | Available: %d | Issued: %d | No overdue books",
                    total, total - issued, issued));
            summaryLabel.setForeground(new Color(0, 130, 0));
        }
        summaryLabel.setFont(summaryLabel.getFont().deriveFont(Font.BOLD));
    }

    // ================= File Handling =================

    // Read all lines at start-up
    private void loadFromFile() {
        Path path = Paths.get(FILE_NAME);
        if (!Files.exists(path)) return;
        try (BufferedReader reader = Files.newBufferedReader(path)) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                Book b = Book.fromCSV(line);
                if (b != null) books.add(b);
            }
        } catch (IOException e) {
            System.err.println("Error loading file: " + e.getMessage());
        }
    }

    // Append a single record
    private void appendToFile(Book book) {
        try (BufferedWriter writer = Files.newBufferedWriter(Paths.get(FILE_NAME),
                StandardOpenOption.CREATE, StandardOpenOption.APPEND)) {
            writer.write(book.toCSV());
            writer.newLine();
        } catch (IOException e) {
            System.err.println("Error writing record: " + e.getMessage());
        }
    }

    // Rewrite the whole file after issue, return or delete
    private void saveAllToFile() {
        try (BufferedWriter writer = Files.newBufferedWriter(Paths.get(FILE_NAME))) {
            for (Book b : books) {
                writer.write(b.toCSV());
                writer.newLine();
            }
        } catch (IOException e) {
            System.err.println("Error updating file: " + e.getMessage());
        }
    }

    // ================= Table model =================

    private class BookTableModel extends AbstractTableModel {
        @Override public int getRowCount()    { return books.size(); }
        @Override public int getColumnCount() { return COLUMNS.length; }
        @Override public String getColumnName(int c) { return COLUMNS[c]; }

        @Override
        public Object getValueAt(int row, int col) {
            Book b = books.get(row);
            switch (col) {
                case 0:  return b.getBookId();
                case 1:  return b.getTitle();
                case 2:  return b.getAuthor();
                case 3:  return b.getCategory();
                case 4:  return b.getStatus();
                case 5:  return b.getIssuedTo();
                default: return b.getIssueDate();
            }
        }
    }

    // ================= Entry point =================

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new LibraryManagementSystem().setVisible(true));
    }
}


// ================= Data model =================
class Book {

    private final String bookId;
    private final String title;
    private final String author;
    private final String category;
    private String status;      // "Available" or "Issued"
    private String issuedTo;    // member name, or "-" when available
    private String issueDate;   // YYYY-MM-DD, or "-" when available

    public Book(String bookId, String title, String author, String category,
                String status, String issuedTo, String issueDate) {
        this.bookId = bookId;
        this.title = title;
        this.author = author;
        this.category = category;
        this.status = status;
        this.issuedTo = issuedTo;
        this.issueDate = issueDate;
    }

    public String getBookId()    { return bookId; }
    public String getTitle()     { return title; }
    public String getAuthor()    { return author; }
    public String getCategory()  { return category; }
    public String getStatus()    { return status; }
    public String getIssuedTo()  { return issuedTo; }
    public String getIssueDate() { return issueDate; }

    public void issue(String member, String date) {
        this.status = "Issued";
        this.issuedTo = member;
        this.issueDate = date;
    }

    public void giveBack() {
        this.status = "Available";
        this.issuedTo = "-";
        this.issueDate = "-";
    }

    // Commas would break the CSV format, so replace them with spaces
    private static String clean(String s) {
        return s.replace(",", " ");
    }

    // Converts the object to one CSV row
    public String toCSV() {
        return clean(bookId) + "," + clean(title) + "," + clean(author) + ","
                + clean(category) + "," + status + "," + clean(issuedTo) + "," + issueDate;
    }

    // Parses one CSV row back to a Book (returns null for a bad row)
    public static Book fromCSV(String line) {
        String[] p = line.split(",", -1);
        if (p.length < 7) {
            return null;
        }
        return new Book(p[0], p[1], p[2], p[3], p[4], p[5], p[6]);
    }
}
