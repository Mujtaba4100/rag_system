# PDF Storage Directory

This folder stores uploaded PDFs for the demo version.

**Note:** This is local storage for demo purposes. In production, PDFs would be stored in Google Cloud Storage (GCS).

## Structure

```
pdf_storage/
├── {user_id}/
│   ├── {uuid}.pdf
│   └── ...
└── ...
```

Each user's files are stored in a subfolder named with their user ID.
