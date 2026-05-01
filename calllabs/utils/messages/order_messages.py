class OrderMessages:

    # Checkout
    ORDER_CREATED         = "Order placed successfully."
    FAILED_CREATE_ORDER   = "Failed to place order. Please try again."

    # Fetch
    ORDER_FETCHED         = "Order details retrieved successfully."
    FAILED_FETCH_ORDER    = "Failed to fetch order details."
    ORDER_NOT_FOUND       = "Order not found."

    ORDERS_FETCHED        = "Orders retrieved successfully."
    FAILED_FETCH_ORDERS   = "Failed to fetch orders."

    # Update
    ORDER_STATUS_UPDATED  = "Order status updated successfully."
    FAILED_UPDATE_STATUS  = "Failed to update order status."

    PAYMENT_UPDATED       = "Payment status updated successfully."
    FAILED_UPDATE_PAYMENT = "Failed to update payment status."

    # Cancel
    ORDER_CANCELLED       = "Order cancelled successfully."
    FAILED_CANCEL_ORDER   = "Failed to cancel order."
    CANCEL_NOT_ALLOWED    = "Only pending or confirmed orders can be cancelled."

    # Cart / checkout guards
    CART_EMPTY            = "Your cart is empty. Add items before checking out."
    HOME_COLLECTION_FIELDS_REQUIRED = (
        "address_line1, city, state, pincode, appointment_date, "
        "slot_label, slot_start_time, and slot_end_time are required for home collection."
    )
    INVALID_APPOINTMENT_DATE = "appointment_date cannot be in the past."
    INVALID_STATUS_TRANSITION = "This status transition is not allowed."