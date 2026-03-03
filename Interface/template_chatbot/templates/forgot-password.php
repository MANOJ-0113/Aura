<?php
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $email = $_POST['email'];

    // Validate email format
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        echo "Invalid email format";
        exit;
    }

    // Generate a unique token
    $token = bin2hex(random_bytes(50));

    // Store the token in your database (This step requires a database)
    // Example: Save token and email to a table named 'password_resets'
    // $conn = new mysqli("localhost", "username", "password", "database_name");
    // $stmt = $conn->prepare("INSERT INTO password_resets (email, token) VALUES (?, ?)");
    // $stmt->bind_param("ss", $email, $token);
    // $stmt->execute();
    // $stmt->close();
    // $conn->close();

    // Password reset link
    $resetLink = "http://yourwebsite.com/reset-password.php?token=" . $token;

    // Email subject & message
    $subject = "Password Reset Request";
    $message = "Hello,\n\nClick the link below to reset your password:\n$resetLink\n\nIf you didn't request this, please ignore this email.\n\nRegards,\nYour Website Team";
    
    // Email headers
    $headers = "From: no-reply@yourwebsite.com\r\n";
    $headers .= "Reply-To: no-reply@yourwebsite.com\r\n";
    $headers .= "Content-Type: text/plain; charset=UTF-8\r\n";

    // Send email
    if (mail($email, $subject, $message, $headers)) {
        echo "success";
    } else {
        echo "Failed to send email.";
    }
}
?>
