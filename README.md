uv pip install -e .


| API               | Method    | Purpose                                  |
| ----------------- | --------- | ---------------------------------------- |
| `/resend-otp`     | POST      | Resend OTP if user missed or expired     |
| `/logout`         | POST      | (Optional) Clear token/session on client |
| `/me`             | GET       | Get logged-in user info (auth required)  |
| `/update-profile` | PUT/PATCH | Allow user to update name/phone          |
| `/delete-account` | DELETE    | (Optional) Account deletion              |


BACKEND RUN COMMAND : `start_calllabs`
UI RUN COMMAND : `npm create vite@latest calllabs-ui`



| Permission             | Super Admin | Admin | Patient |
| ---------------------- | :---------: | :---: | :-----: |
| **System**             |             |       |         |
| `MANAGE_ALL`           |      ✅      |   ❌   |    ❌    |
| **Tests**              |             |       |         |
| `VIEW_TEST`            |      ✅      |   ✅   |    ✅    |
| `CREATE_TEST`          |      ✅      |   ✅   |    ❌    |
| `UPDATE_TEST`          |      ✅      |   ✅   |    ❌    |
| `DELETE_TEST`          |      ✅      |   ✅   |    ❌    |
| **Categories**         |             |       |         |
| `VIEW_CATEGORY`        |      ✅      |   ✅   |    ✅    |
| `CREATE_CATEGORY`      |      ✅      |   ✅   |    ❌    |
| `UPDATE_CATEGORY`      |      ✅      |   ✅   |    ❌    |
| `DELETE_CATEGORY`      |      ✅      |   ✅   |    ❌    |
| **Packages**           |             |       |         |
| `VIEW_PACKAGE`         |      ✅      |   ✅   |    ✅    |
| `CREATE_PACKAGE`       |      ✅      |   ✅   |    ❌    |
| `UPDATE_PACKAGE`       |      ✅      |   ✅   |    ❌    |
| `DELETE_PACKAGE`       |      ✅      |   ✅   |    ❌    |
| **Cart**               |             |       |         |
| `MANAGE_OWN_CART`      |      ✅      |   ✅   |    ✅    |
| **Orders**             |             |       |         |
| `CHECKOUT`             |      ✅      |   ✅   |    ✅    |
| `VIEW_OWN_ORDERS`      |      ✅      |   ✅   |    ✅    |
| `VIEW_ALL_ORDERS`      |      ✅      |   ✅   |    ❌    |
| `UPDATE_ORDER`         |      ✅      |   ✅   |    ❌    |
| `CANCEL_OWN_ORDER`     |      ✅      |   ✅   |    ✅    |
| `CANCEL_ANY_ORDER`     |      ✅      |   ✅   |    ❌    |
| `UPDATE_PAYMENT`       |      ✅      |   ✅   |    ✅    |
| **Reports**            |             |       |         |
| `VIEW_OWN_REPORTS`     |      ✅      |   ❌   |    ✅    |
| `VIEW_ALL_REPORTS`     |      ✅      |   ✅   |    ❌    |
| `UPLOAD_REPORT`        |      ✅      |   ✅   |    ❌    |
| **Coupons**            |             |       |         |
| `VIEW_ACTIVE_COUPONS`  |      ✅      |   ❌   |    ✅    |
| `VALIDATE_COUPON`      |      ✅      |   ❌   |    ✅    |
| `APPLY_COUPON`         |      ✅      |   ❌   |    ✅    |
| `VIEW_OWN_COUPON_HIST` |      ✅      |   ❌   |    ✅    |
| `VIEW_ALL_COUPONS`     |      ✅      |   ✅   |    ❌    |
| `CREATE_COUPON`        |      ✅      |   ✅   |    ❌    |
| `UPDATE_COUPON`        |      ✅      |   ✅   |    ❌    |
| `DELETE_COUPON`        |      ✅      |   ✅   |    ❌    |
| `TOGGLE_COUPON`        |      ✅      |   ✅   |    ❌    |
| **Users**              |             |       |         |
| `VIEW_ALL_USERS`       |      ✅      |   ✅   |    ❌    |
| `UPDATE_ANY_USER`      |      ✅      |   ✅   |    ❌    |
| `DISABLE_USER`         |      ✅      |   ❌   |    ❌    |
| **Profile**            |             |       |         |
| `VIEW_OWN_PROFILE`     |      ✅      |   ✅   |    ✅    |
| `UPDATE_OWN_PROFILE`   |      ✅      |   ✅   |    ✅    |
| `DELETE_OWN_PROFILE`   |      ✅      |   ✅   |    ✅    |
