class CouponMessages:

    # Create
    COUPON_CREATED          = "Coupon created successfully."
    FAILED_CREATE_COUPON    = "Failed to create coupon."
    COUPON_ALREADY_EXISTS   = "A coupon with this code already exists."

    # Fetch
    COUPON_FETCHED          = "Coupon details retrieved successfully."
    FAILED_FETCH_COUPON     = "Failed to fetch coupon details."
    COUPON_NOT_FOUND        = "Coupon not found."

    ALL_COUPONS_FETCHED     = "All coupons fetched successfully."
    FAILED_FETCH_COUPONS    = "Failed to fetch coupons."

    # Update
    COUPON_UPDATED          = "Coupon updated successfully."
    FAILED_UPDATE_COUPON    = "Failed to update coupon."

    # Delete
    COUPON_DELETED          = "Coupon deleted successfully."
    FAILED_DELETE_COUPON    = "Failed to delete coupon."

    # Toggle
    COUPON_STATUS_TOGGLED   = "Coupon status toggled successfully."
    FAILED_TOGGLE_COUPON    = "Failed to toggle coupon status."

    # Validate (user applies at checkout)
    COUPON_VALID            = "Coupon applied successfully."
    FAILED_VALIDATE_COUPON  = "Failed to validate coupon."
    COUPON_EXPIRED          = "This coupon has expired or is no longer active."
    COUPON_MAX_USES_REACHED = "This coupon has reached its maximum usage limit."
    COUPON_USER_LIMIT       = "You have already used this coupon the maximum number of times."
    COUPON_MIN_ORDER        = "Your order total does not meet the minimum required amount for this coupon."
    COUPON_INVALID          = "Invalid coupon code."

    # Apply (record after order)
    COUPON_APPLIED          = "Coupon usage recorded successfully."
    FAILED_APPLY_COUPON     = "Failed to record coupon usage."

    # User: active coupons
    ACTIVE_COUPONS_FETCHED  = "Available coupons fetched successfully."
    FAILED_FETCH_ACTIVE     = "Failed to fetch available coupons."

    # User: history
    COUPON_HISTORY_FETCHED  = "Coupon usage history fetched successfully."
    FAILED_FETCH_HISTORY    = "Failed to fetch coupon usage history."