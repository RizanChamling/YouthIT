// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    if (typeof stripePublicKey === 'undefined') {
        console.error('Stripe public key is not defined');
        return;
    }

    // Initialize Stripe
    const stripe = Stripe(stripePublicKey);
    const elements = stripe.elements();

    // Create card Element and mount it
    const cardElement = elements.create('card', {
        style: {
            base: {
                fontSize: '16px',
                color: '#32325d',
                '::placeholder': {
                    color: '#aab7c4'
                }
            },
            invalid: {
                color: '#fa755a',
                iconColor: '#fa755a'
            }
        }
    });

    cardElement.mount('#card-element');

    // Handle real-time validation errors
    cardElement.on('change', function(event) {
        const displayError = document.getElementById('card-errors');
        if (event.error) {
            displayError.textContent = event.error.message;
            displayError.style.display = 'block';
        } else {
            displayError.textContent = '';
            displayError.style.display = 'none';
        }
    });

    // Handle form submission
    const form = document.getElementById('payment-form');
    const submitButton = document.getElementById('submit-button');

    form.addEventListener('submit', async function(event) {
    event.preventDefault();

    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }

    // Password validation
    const password = document.getElementById('password').value;
    const passwordConfirm = document.getElementById('password_confirm').value;
    
    if (password !== passwordConfirm) {
        const errorElement = document.getElementById('card-errors');
        errorElement.textContent = 'Passwords do not match';
        errorElement.style.display = 'block';
        return;
    }

    // Disable the submit button to prevent repeated clicks
    submitButton.disabled = true;
    submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';

    try {
        // Create PaymentIntent on the server
        const response = await fetch('/create-payment-intent/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': document.querySelector('#payment-form [name=csrfmiddlewaretoken]').value
            },
            body: JSON.stringify({
                first_name: document.getElementById('firstName').value,
                last_name: document.getElementById('lastName').value,
                email: document.getElementById('email').value,
                phone: document.getElementById('phone').value,
                password: document.getElementById('password').value
            })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Failed to create payment intent');
        }

        // Confirm the card payment
        const { error, paymentIntent } = await stripe.confirmCardPayment(data.client_secret, {
            payment_method: {
                card: cardElement,
                billing_details: {
                    name: `${document.getElementById('firstName').value} ${document.getElementById('lastName').value}`,
                    email: document.getElementById('email').value,
                    phone: document.getElementById('phone').value
                }
            }
        });

        if (error) {
            // Handle payment error
            const errorElement = document.getElementById('card-errors');
            errorElement.textContent = error.message;
            errorElement.style.display = 'block';
            submitButton.disabled = false;
            submitButton.innerHTML = `Pay $${coursePrice}`;
        } else if (paymentIntent.status === 'succeeded') {
            // Payment successful - redirect to success page with payment intent ID
            window.location.href = `/payment-success/?payment_intent=${paymentIntent.id}`;
        }
    } catch (error) {
        console.error('Payment error:', error);
        const errorElement = document.getElementById('card-errors');
        errorElement.textContent = error.message || 'An unexpected error occurred. Please try again.';
        errorElement.style.display = 'block';
        submitButton.disabled = false;
        submitButton.innerHTML = `Pay $${coursePrice}`;
        }
    });
});
