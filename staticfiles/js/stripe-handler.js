document.addEventListener('DOMContentLoaded', function() {
    try {
        const checkoutButtons = document.querySelectorAll('.checkout-button');
        console.log('Found checkout buttons:', checkoutButtons.length);
        
        checkoutButtons.forEach(button => {
            button.addEventListener('click', async function(e) {
                e.preventDefault();
                console.log('Checkout button clicked');
                
                try {
                    // Disable all checkout buttons to prevent double clicks
                    checkoutButtons.forEach(btn => {
                        btn.disabled = true;
                        btn.innerHTML = 'Processing...';
                    });
                    
                    // Get CSRF token from the hidden form
                    const csrfToken = document.querySelector('#csrf-form [name=csrfmiddlewaretoken]').value;
                    console.log('CSRF Token:', csrfToken ? 'Found' : 'Not found');
                    
                    const response = await fetch('/course/process-payment/', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': csrfToken
                        }
                    });
                    
                    console.log('Response status:', response.status);
                    
                    if (!response.ok) {
                        const errorData = await response.json().catch(() => ({}));
                        console.error('Response error:', errorData);
                        throw new Error(errorData.error || `Payment request failed: ${response.status}`);
                    }
                    
                    const session = await response.json();
                    console.log('Payment session created:', session);
                    
                    if (session.error) {
                        throw new Error(session.error);
                    }
                    
                    // Redirect to Stripe Checkout
                    const result = await stripe.redirectToCheckout({
                        sessionId: session.id
                    });
                    
                    if (result.error) {
                        throw new Error(result.error.message);
                    }
                } catch (error) {
                    console.error('Payment error:', error);
                    alert('Payment failed: ' + error.message);
                    
                    // Re-enable buttons and restore original text
                    checkoutButtons.forEach(btn => {
                        btn.disabled = false;
                        btn.innerHTML = btn.getAttribute('data-original-text') || 'Get Started - $199';
                    });
                }
            });
            
            // Store original button text
            button.setAttribute('data-original-text', button.innerHTML);
        });
    } catch (error) {
        console.error('Setup error:', error);
    }
});
