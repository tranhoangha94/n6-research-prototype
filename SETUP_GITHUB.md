# Dựng repo GitHub thật từ template này

## 1. Tạo repo và đẩy code lên

```bash
cd PrototypeProject
git init
git add -A
git commit -m "Init prototype project — N6 bai toan 4"
gh repo create <ten-repo> --private --source=. --remote=origin
git push -u origin main
```

(Không có `gh` CLI thì tạo repo thủ công trên github.com rồi `git remote add origin <url>` + `git push -u origin main`.)

## 2. Bật branch protection để bot THẬT SỰ chặn được merge

Mặc định, workflow `pr-guard.yml` chỉ **chạy và báo đỏ/xanh** — nó không tự chặn nút Merge trừ khi bạn bật rule sau:

1. Vào repo trên GitHub → **Settings → Branches**.
2. **Add branch protection rule** cho `main`.
3. Tick **Require status checks to pass before merging**.
4. Tìm và chọn đúng 4 job (chỉ hiện ra sau khi workflow đã chạy ít nhất 1 lần trên 1 PR bất kỳ):
   - `Quet lo key/secret`
   - `Quet lo thong tin ca nhan`
   - `Kiem tra AI log`
   - `Build va Test (bao gom test auth)`
5. (Khuyến nghị) Tick thêm **Require a pull request before merging** để không ai push thẳng lên `main` né qua bot.
6. Save.

## 3. Mời thành viên nhóm/học viên vào repo

**Settings → Collaborators and teams** → Add people, hoặc convert thành GitHub Classroom nếu khóa học đã dùng.

## 4. Kiểm tra bot hoạt động đúng

Tạo 1 PR thử nghiệm cố tình vi phạm (vd thêm 1 dòng `AWS_SECRET_KEY = "AKIA..."` giả) để xác nhận `secret-scan` đỏ và nút Merge bị khoá — rồi revert lại trước khi dùng thật với học viên.
