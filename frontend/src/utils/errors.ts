export function getApiErrorMessage(status: number): string {
  switch (status) {
    case 400:
      return 'Invalid request.'

    case 404:
      return 'The requested resource was not found.'

    case 422:
      return 'Please check your input and try again.'

    case 503:
      return 'The service is temporarily unavailable.'

    default:
      if (status >= 500) {
        return 'Something went wrong on the server.'
      }

      return 'Unable to complete the request.'
  }
}

export async function fetchWithNetworkError(
  url: string,
): Promise<Response> {
  try {
    return await fetch(url)
  } catch {
    throw new Error(
      'Unable to connect to the server. Please try again.',
    )
  }
}