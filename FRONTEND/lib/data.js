export const mockReviews = [
  {
    id: 'pr-1',
    repository: 'acme-corp/frontend-app',
    prNumber: 101,
    prTitle: 'Feat: Add user authentication flow',
    author: 'alice.dev',
    status: 'Approved',
    score: 9.2,
    summary: 'Excellent implementation of the authentication logic. The code is clean, well-structured, and follows best practices. A few minor suggestions were made for improving environment variable handling, which have been addressed.',
    timestamp: '2024-07-21T10:30:00Z',
    comments: [
      {
        file: 'src/lib/auth.js',
        line: 45,
        type: 'Suggestion',
        commentText: 'Consider using a dedicated function to parse JWT tokens to improve modularity.'
      }
    ]
  },
  {
    id: 'pr-2',
    repository: 'acme-corp/backend-service',
    prNumber: 234,
    prTitle: 'Fix: Resolve race condition in data processing',
    author: 'bob.eng',
    status: 'Changes Requested',
    score: 4.5,
    summary: 'The proposed fix introduces a potential memory leak by not properly clearing resources. Additionally, a critical security vulnerability was found in the new dependency added. The overall approach needs rethinking.',
    timestamp: '2024-07-21T09:15:00Z',
    comments: [
      {
        file: 'services/worker.js',
        line: 112,
        type: 'Bug',
        commentText: 'This async operation is not awaited, which could lead to unpredictable behavior under load.'
      },
      {
        file: 'package.json',
        line: 28,
        type: 'Security',
        commentText: 'The `left-pad` library version `1.1.0` has a known security vulnerability. Please update to the latest version.'
      }
    ]
  },
  {
    id: 'pr-3',
    repository: 'acme-corp/frontend-app',
    prNumber: 102,
    prTitle: 'Refactor: Migrate state management to Zustand',
    author: 'charlie.ux',
    status: 'Pending',
    score: 7.8,
    summary: 'The migration to Zustand looks promising and simplifies the component tree significantly. The review is pending CI checks and a final performance benchmark against the old Redux implementation.',
    timestamp: '2024-07-22T11:00:00Z',
    comments: [
      {
        file: 'src/stores/userStore.js',
        line: 15,
        type: 'Suggestion',
        commentText: 'Adding a `reset` action to this store would be helpful for handling user logout scenarios cleanly.'
      }
    ]
  },
  {
    id: 'pr-4',
    repository: 'acme-corp/design-system',
    prNumber: 55,
    prTitle: 'Docs: Update button component documentation',
    author: 'alice.dev',
    status: 'Approved',
    score: 10,
    summary: 'Perfectly clear and concise documentation update. All examples are working and easy to understand. No issues found.',
    timestamp: '2024-07-20T14:00:00Z',
    comments: []
  },
  {
    id: 'pr-5',
    repository: 'acme-corp/backend-service',
    prNumber: 235,
    prTitle: 'Feat: Implement new reporting API endpoint',
    author: 'dave.ops',
    status: 'Changes Requested',
    score: 6.1,
    summary: 'The new endpoint works, but lacks proper input validation, posing a security risk. The database query is also inefficient and could cause performance issues. Please add validation and optimize the query.',
    timestamp: '2024-07-22T15:05:00Z',
    comments: [
      {
        file: 'api/routes/reports.js',
        line: 33,
        type: 'Security',
        commentText: 'The `startDate` and `endDate` parameters are used directly in a query without sanitization. This is a potential SQL injection vector.'
      },
      {
        file: 'api/models/reportModel.js',
        line: 78,
        type: 'Bug',
        commentText: 'This query performs a full table scan. An index on the `createdAt` column is highly recommended.'
      }
    ]
  },
  {
    id: 'pr-6',
    repository: 'acme-corp/mobile-app',
    prNumber: 88,
    prTitle: 'Style: Adjust login screen layout for smaller devices',
    author: 'charlie.ux',
    status: 'Approved',
    score: 8.5,
    summary: 'The layout adjustments work well on all tested devices. The UI is now much more responsive. Good job!',
    timestamp: '2024-07-19T18:20:00Z',
    comments: [
      {
        file: 'screens/LoginScreen.js',
        line: 92,
        type: 'Suggestion',
        commentText: 'Using a `SafeAreaView` component here might prevent the button from overlapping with the home indicator on iOS.'
      }
    ]
  },
  {
    id: 'pr-7',
    repository: 'acme-corp/data-pipeline',
    prNumber: 401,
    prTitle: 'Feat: Add support for Parquet file format',
    author: 'eve.data',
    status: 'Pending',
    score: 8.0,
    summary: 'Initial implementation looks solid. The core logic for reading Parquet files is correct. Awaiting results from the integration test suite before approval.',
    timestamp: '2024-07-22T16:00:00Z',
    comments: []
  },
  {
    id: 'pr-8',
    repository: 'acme-corp/frontend-app',
    prNumber: 103,
    prTitle: 'Fix: User profile picture not updating',
    author: 'bob.eng',
    status: 'Changes Requested',
    score: 3.2,
    summary: 'This fix causes a regression where the user\'s name disappears after updating their profile picture. The caching logic seems to be overly aggressive and incorrect. Needs a complete rework.',
    timestamp: '2024-07-21T13:45:00Z',
    comments: [
      {
        file: 'src/components/Profile.js',
        line: 205,
        type: 'Bug',
        commentText: 'The component does not re-fetch user data after the image upload is complete, leading to stale data being displayed.'
      },
      {
        file: 'src/hooks/useUser.js',
        line: 50,
        type: 'Bug',
        commentText: 'The cache invalidation key is incorrect, causing other parts of the user profile to be cleared erroneously.'
      }
    ]
  },
  {
    id: 'pr-9',
    repository: 'acme-corp/infra-config',
    prNumber: 76,
    prTitle: 'Sec: Rotate database credentials',
    author: 'dave.ops',
    status: 'Approved',
    score: 9.8,
    summary: 'Credential rotation was executed flawlessly. The new secrets are correctly configured in the vault and deployed to all environments. Excellent work on the automation script.',
    timestamp: '2024-07-18T11:55:00Z',
    comments: []
  },
  {
    id: 'pr-10',
    repository: 'acme-corp/frontend-app',
    prNumber: 104,
    prTitle: 'Feat: Interactive dashboard charts',
    author: 'charlie.ux',
    status: 'Pending',
    score: 8.8,
    summary: 'The new interactive charts are a great addition. The implementation using D3 is clean. Pending a review from the accessibility team to ensure it meets WCAG standards.',
    timestamp: '2024-07-22T18:30:00Z',
    comments: [
      {
        file: 'src/components/charts/BarChart.js',
        line: 150,
        type: 'Suggestion',
        commentText: 'Adding ARIA labels to the chart elements would significantly improve screen reader support.'
      }
    ]
  },
  {
    id: 'pr-11',
    repository: 'acme-corp/docs',
    prNumber: 302,
    prTitle: 'Chore: Fix typos in API documentation',
    author: 'alice.dev',
    status: 'Approved',
    score: 10,
    summary: 'Simple but necessary fixes. Thanks for catching these!',
    timestamp: '2024-07-17T10:00:00Z',
    comments: []
  },
  {
    id: 'pr-12',
    repository: 'acme-corp/design-system',
    prNumber: 56,
    prTitle: 'Feat: Add new "Toast" component',
    author: 'charlie.ux',
    status: 'Changes Requested',
    score: 7.1,
    summary: 'The component functionality is good, but the styling is inconsistent with our existing notification components. The animation is also a bit jarring. Please align the design and smooth out the transition.',
    timestamp: '2024-07-20T16:40:00Z',
    comments: [
      {
        file: 'src/components/Toast.css',
        line: 12,
        type: 'Suggestion',
        commentText: 'The box-shadow value does not match the standard elevation tokens defined in our design system.'
      },
      {
        file: 'src/components/Toast.js',
        line: 55,
        type: 'Suggestion',
        commentText: 'Consider using a CSS transition for the fade-in/fade-out effect instead of a keyframe animation for better performance.'
      }
    ]
  },
  {
    id: 'pr-13',
    repository: 'acme-corp/backend-service',
    prNumber: 236,
    prTitle: 'Refactor: Simplify payment processing logic',
    author: 'bob.eng',
    status: 'Approved',
    score: 9.5,
    summary: 'This refactoring greatly improves the readability and maintainability of the payment service. The new structure is much easier to follow and test. Great work!',
    timestamp: '2024-07-22T12:10:00Z',
    comments: []
  },
  {
    id: 'pr-14',
    repository: 'acme-corp/mobile-app',
    prNumber: 89,
    prTitle: 'Feat: Add biometric login',
    author: 'alice.dev',
    status: 'Pending',
    score: 9.0,
    summary: 'The biometric login feature is well-implemented for both iOS and Android. The code is clean. The PR is pending final sign-off from the security team.',
    timestamp: '2024-07-22T19:00:00Z',
    comments: [
      {
        file: 'native/AuthHandler.android.js',
        line: 78,
        type: 'Security',
        commentText: 'Ensure that the fallback to password entry is properly rate-limited to prevent brute-force attacks.'
      }
    ]
  },
  {
    id: 'pr-15',
    repository: 'acme-corp/data-pipeline',
    prNumber: 402,
    prTitle: 'Perf: Optimize data aggregation job',
    author: 'eve.data',
    status: 'Changes Requested',
    score: 5.9,
    summary: 'While the job is faster, it now consumes significantly more memory, causing failures in the production environment. The approach needs to be revised to balance speed and memory usage.',
    timestamp: '2024-07-21T17:00:00Z',
    comments: [
      {
        file: 'jobs/aggregator.py',
        line: 210,
        type: 'Bug',
        commentText: 'Loading the entire dataset into a Pandas DataFrame is not scalable. Consider processing the data in chunks or using a distributed computing framework like Dask or Spark.'
      }
    ]
  }
];