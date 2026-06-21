uv pip install -e .


| API               | Method    | Purpose                                  |
| ----------------- | --------- | ---------------------------------------- |
| `/resend-otp`     | POST      | Resend OTP if user missed or expired     |
| `/logout`         | POST      | (Optional) Clear token/session on client |
| `/me`             | GET       | Get logged-in user info (auth required)  |
| `/update-profile` | PUT/PATCH | Allow user to update name/phone          |
| `/delete-account` | DELETE    | (Optional) Account deletion              |


BACKEND RUN COMMAND : start_calllabs
UI RUN COMMAND : npm create vite@latest calllabs-ui